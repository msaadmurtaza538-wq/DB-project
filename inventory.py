from datetime import datetime
from decimal import Decimal, InvalidOperation
from flask import Blueprint, render_template, request, session, flash, redirect, url_for
from flask_login import login_required, current_user
from models import db, BranchInventory, InventoryItem, IngredientCatalog, Supplier, MenuIngredientSubstitution
from sqlalchemy.orm import joinedload

inventory_bp = Blueprint('inventory', __name__, url_prefix='/inventory')

@inventory_bp.route('/')
@login_required
def dashboard():
    # Only Manager, Assistant Manager, or Inventory Manager can see Inventory
    if session.get('role_id') not in [1, 2, 8]:
        flash("You do not have permission to view the inventory.", "danger")
        return redirect(url_for('index'))
        
    branch_id = session.get('branch_id')
    
    # Master-Detail join: Fetch Branch Inventory and its items
    inventory_record = BranchInventory.query.filter_by(branch_id=branch_id).first()

    if inventory_record:
        existing_ids = {i.ingredient_id for i in InventoryItem.query.filter_by(inventory_id=inventory_record.inventory_id).all()}
        swap_ids = set()
        for sub in MenuIngredientSubstitution.query.all():
            swap_ids.add(sub.original_ingredient_id)
            swap_ids.add(sub.replacement_ingredient_id)
        missing_swap_ids = swap_ids - existing_ids
        if missing_swap_ids:
            default_supplier = Supplier.query.order_by(Supplier.supplier_id).first()
            if default_supplier:
                for ing_id in missing_swap_ids:
                    db.session.add(InventoryItem(
                        inventory_id=inventory_record.inventory_id,
                        ingredient_id=ing_id,
                        supplier_id=default_supplier.supplier_id,
                        quantity_on_hand=0
                    ))
                inventory_record.last_updated = datetime.now()
                db.session.commit()
    
    if not inventory_record:
        flash("No inventory record found for this branch.", "warning")
        suppliers = Supplier.query.order_by(Supplier.supplier_name).all()
        return render_template('inventory.html', inventory=None, items=[], suppliers=suppliers)
        
    # Eager load the relationships to avoid N+1 queries
    items = InventoryItem.query.filter_by(inventory_id=inventory_record.inventory_id)\
                .options(joinedload(InventoryItem.ingredient), joinedload(InventoryItem.supplier)).all()
                
    # Prepare data for the UI, checking low stock
    inventory_data = []
    low_stock_count = 0
    
    for item in items:
        qty = float(item.quantity_on_hand)
        min_threshold = float(item.ingredient.global_min_threshold)
        
        is_low = qty <= min_threshold
        if is_low:
            low_stock_count += 1
            
        inventory_data.append({
            'ingredient_id': item.ingredient_id,
            'name': item.ingredient.ingredient_name,
            'qty': qty,
            'unit': item.ingredient.measurement_unit,
            'min_threshold': min_threshold,
            'is_low_stock': is_low,
            'supplier_name': item.supplier.supplier_name,
            'supplier_contact': item.supplier.contact_name,
            'supplier_phone': item.supplier.phone
        })

    suppliers = Supplier.query.order_by(Supplier.supplier_name).all()
    return render_template('inventory.html', 
                           inventory=inventory_record, 
                           items=inventory_data, 
                           low_stock_count=low_stock_count,
                           suppliers=suppliers)


@inventory_bp.route('/restock', methods=['POST'])
@login_required
def restock():
    """Add delivered stock to one ingredient of the manager's own branch."""
    if session.get('role_id') not in [1, 2, 8]:
        flash("You do not have permission to add stock.", "danger")
        return redirect(url_for('index'))

    inventory_record = BranchInventory.query.filter_by(branch_id=session.get('branch_id')).first()
    try:
        ingredient_id = int(request.form.get('ingredient_id', ''))
        amount = Decimal(request.form.get('quantity', '')).quantize(Decimal('0.01'))
    except (ValueError, InvalidOperation):
        flash("Enter a valid quantity to add.", "danger")
        return redirect(url_for('inventory.dashboard'))

    if amount <= 0 or amount > Decimal('100000'):
        flash("Quantity must be more than 0 and no more than 100,000.", "danger")
        return redirect(url_for('inventory.dashboard'))

    item = None
    if inventory_record:
        item = InventoryItem.query.filter_by(inventory_id=inventory_record.inventory_id,
                                             ingredient_id=ingredient_id).first()
    if not item:
        flash("That item is not in this branch's inventory.", "danger")
        return redirect(url_for('inventory.dashboard'))

    item.quantity_on_hand = item.quantity_on_hand + amount
    inventory_record.last_updated = datetime.now()
    db.session.commit()
    flash(f"Added {amount} {item.ingredient.measurement_unit} of {item.ingredient.ingredient_name}. "
          f"Now {item.quantity_on_hand} {item.ingredient.measurement_unit} on hand.", "success")
    return redirect(url_for('inventory.dashboard'))


@inventory_bp.route('/add-ingredient', methods=['POST'])
@login_required
def add_ingredient():
    """Add a new ingredient to the catalog (if needed) and to this branch's inventory."""
    if session.get('role_id') not in [1, 2, 8]:
        flash("You do not have permission to add ingredients.", "danger")
        return redirect(url_for('index'))

    name = (request.form.get('ingredient_name') or '').strip()
    unit = (request.form.get('measurement_unit') or '').strip()
    try:
        min_threshold = Decimal(request.form.get('global_min_threshold', '')).quantize(Decimal('0.01'))
        qty_on_hand = Decimal(request.form.get('quantity_on_hand', '')).quantize(Decimal('0.01'))
        supplier_id = int(request.form.get('supplier_id', ''))
    except (ValueError, InvalidOperation):
        flash("Enter valid numbers for threshold, quantity, and supplier.", "danger")
        return redirect(url_for('inventory.dashboard'))

    if not name or not unit:
        flash("Ingredient name and measurement unit are required.", "danger")
        return redirect(url_for('inventory.dashboard'))

    if min_threshold < 0 or qty_on_hand < 0:
        flash("Threshold and quantity cannot be negative.", "danger")
        return redirect(url_for('inventory.dashboard'))

    branch_id = session.get('branch_id')
    try:
        inventory_record = BranchInventory.query.filter_by(branch_id=branch_id).first()
        if not inventory_record:
            inventory_record = BranchInventory(branch_id=branch_id, last_updated=datetime.now())
            db.session.add(inventory_record)
            db.session.flush()

        ingredient = IngredientCatalog.query.filter(
            db.func.lower(IngredientCatalog.ingredient_name) == name.lower()
        ).first()

        if not ingredient:
            ingredient = IngredientCatalog(
                ingredient_name=name,
                measurement_unit=unit,
                global_min_threshold=min_threshold
            )
            db.session.add(ingredient)
            db.session.flush()

        existing_item = InventoryItem.query.filter_by(
            inventory_id=inventory_record.inventory_id,
            ingredient_id=ingredient.ingredient_id
        ).first()
        if existing_item:
            flash(f"{ingredient.ingredient_name} is already in this branch's inventory.", "warning")
            return redirect(url_for('inventory.dashboard'))

        new_item = InventoryItem(
            inventory_id=inventory_record.inventory_id,
            ingredient_id=ingredient.ingredient_id,
            supplier_id=supplier_id,
            quantity_on_hand=qty_on_hand
        )
        db.session.add(new_item)
        inventory_record.last_updated = datetime.now()
        db.session.commit()
        flash(f"Added new ingredient '{ingredient.ingredient_name}' ({qty_on_hand} {ingredient.measurement_unit}) to inventory.", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Error adding ingredient: {str(e)}", "danger")

    return redirect(url_for('inventory.dashboard'))
