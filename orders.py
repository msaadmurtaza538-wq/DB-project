import os
import re
from flask import Blueprint, render_template, request, session, redirect, url_for, flash, jsonify, current_app
from flask_login import login_required, current_user
from models import db, DiningTable, MenuItem, Order, OrderItem, OrderItemModification, IngredientCatalog, Recipe, Branch, MenuIngredientSubstitution, BranchInventory, InventoryItem, Reservation, Customer, Supplier
from customers import is_valid_phone, PHONE_MESSAGE
from datetime import datetime, timedelta
from decimal import Decimal, InvalidOperation

orders_bp = Blueprint('orders', __name__, url_prefix='/orders')

# A booking holds its table from 30 minutes before the booked time until 2 hours after it.
RESERVATION_HOLD_BEFORE = timedelta(minutes=30)
RESERVATION_LENGTH = timedelta(hours=2)


def ingredients_needed(lines):
    """Total recipe ingredients for a list of (menu_item_id, quantity, swaps) lines.

    swaps is a dict mapping removed_ingredient_id -> added_ingredient_id (or None).
    """
    totals = {}
    for line in lines:
        menu_item_id, quantity = line[0], line[1]
        swaps = line[2] if len(line) > 2 and line[2] else {}
        for recipe in Recipe.query.filter_by(menu_item_id=menu_item_id).all():
            ing_id = recipe.ingredient_id
            if ing_id in swaps:
                ing_id = swaps[ing_id]
                if ing_id is None:
                    continue
            totals[ing_id] = totals.get(ing_id, 0) + float(recipe.default_quantity) * quantity
    return totals


def find_stock_shortage(branch_id, cart):
    """Return a message if the branch cannot make everything in the cart, otherwise None.

    Stock is only deducted when an order is paid, so ingredients already needed by other
    unpaid orders are counted as taken. Ingredients the branch does not track are ignored.
    """
    inventory = BranchInventory.query.filter_by(branch_id=branch_id).first()
    if not inventory:
        return None
    on_hand = {i.ingredient_id: float(i.quantity_on_hand)
               for i in InventoryItem.query.filter_by(inventory_id=inventory.inventory_id).all()}

    unpaid_items = db.session.query(OrderItem).join(
        Order, Order.order_id == OrderItem.order_id).filter(
        Order.branch_id == branch_id, Order.order_state != 'Completed').all()
    unpaid_lines = []
    for oi in unpaid_items:
        swaps = {m.removed_ingredient_id: m.added_ingredient_id
                 for m in oi.modifications if m.removed_ingredient_id is not None}
        unpaid_lines.append((oi.menu_item_id, oi.quantity, swaps))
    taken = ingredients_needed(unpaid_lines)

    cart_lines = []
    for line in cart:
        swaps = {int(m['removed_id']): (int(m['added_id']) if m.get('added_id') else None)
                 for m in line.get('modifications', []) if m.get('removed_id') is not None}
        cart_lines.append((int(line['menu_item_id']), int(line['quantity']), swaps))
    needed = ingredients_needed(cart_lines)

    for ingredient_id, amount in needed.items():
        if ingredient_id not in on_hand:
            continue
        free = on_hand[ingredient_id] - taken.get(ingredient_id, 0)
        if amount > free + 1e-9:
            ingredient = IngredientCatalog.query.get(ingredient_id)
            unit = ingredient.measurement_unit
            return (f"Not enough {ingredient.ingredient_name} in stock. "
                    f"Needed {amount:g} {unit}, only {max(free, 0):g} {unit} available.")
    return None


@orders_bp.route('/table_map')
@login_required
def table_map():
    # Waiters, Managers, Assistant Managers, Cashiers can see this
    if session.get('role_id') in [3, 4, 7, 9]: # Chef cannot see table map
        flash("Unauthorized access.", "danger")
        return redirect(url_for('index'))
        
    branch_id = session.get('branch_id')
    
    # Fetch all physical tables for the branch
    tables = DiningTable.query.filter_by(branch_id=branch_id).filter(DiningTable.table_number > 0).all()
    
    # Tables held by a booking right now (earliest booking wins if two overlap the hold)
    now = datetime.now()
    nearby = Reservation.query.join(DiningTable).filter(
        DiningTable.branch_id == branch_id,
        Reservation.reservation_date.in_([now.date() - timedelta(days=1), now.date()])).all()
    reserved = {}
    for booking in sorted(nearby, key=lambda r: datetime.combine(r.reservation_date, r.reservation_time)):
        start = datetime.combine(booking.reservation_date, booking.reservation_time)
        if start - RESERVATION_HOLD_BEFORE <= now < start + RESERVATION_LENGTH:
            reserved.setdefault(booking.table_id, booking)

    # Fetch active dine-in orders mapped by table_id
    active_dine_in = Order.query.filter_by(branch_id=branch_id, order_type='Dine-In').filter(Order.order_state != 'Completed').order_by(Order.order_id.asc()).all()
    active_orders_by_table = {o.table_id: o for o in active_dine_in}

    # Fetch active takeaway orders
    takeaway_orders = Order.query.filter_by(branch_id=branch_id, order_type='Takeaway').filter(Order.order_state != 'Completed').all()
    
    return render_template('table_map.html', tables=tables, takeaway_orders=takeaway_orders, reserved=reserved, active_orders_by_table=active_orders_by_table)

@orders_bp.route('/takeaway')
@login_required
def takeaway():
    branch_id = session.get('branch_id')
    # Find a virtual table for this branch (e.g. 999, 1999)
    virtual_table = DiningTable.query.filter_by(branch_id=branch_id, table_state='Virtual').first()
    
    if not virtual_table:
        flash("Takeaway is not configured for this branch.", "danger")
        return redirect(url_for('orders.table_map'))
        
    return redirect(url_for('orders.order_entry', table_id=virtual_table.table_id))

@orders_bp.route('/checkout-table/<int:table_id>')
@login_required
def checkout_table(table_id):
    # Security: Verify table belongs to this branch
    table = DiningTable.query.get_or_404(table_id)
    if table.branch_id != session.get('branch_id'):
        flash("Unauthorized access to table.", "danger")
        return redirect(url_for('orders.table_map'))

    # Find the most recent active order for this table
    from models import Order
    order = Order.query.filter_by(table_id=table_id).filter(Order.order_state != 'Completed').order_by(Order.order_id.desc()).first()

    if order:
        if order.order_state != 'Served':
            flash(f"Payment can only be taken when the order is Served (current state: {order.order_state}).", "warning")
            return redirect(url_for('orders.table_map'))
        return redirect(url_for('billing.checkout', order_id=order.order_id))
    else:
        flash("No active order found for this table.", "warning")
        return redirect(url_for('orders.table_map'))

@orders_bp.route('/customer-check/<int:table_id>', methods=['GET', 'POST'])
@login_required
def customer_check(table_id):
    table = DiningTable.query.get_or_404(table_id)
    if table.branch_id != session.get('branch_id'):
        flash("Unauthorized access to table.", "danger")
        return redirect(url_for('orders.table_map'))

    show_register = False
    prefill_phone = ''

    if request.method == 'POST':
        action = request.form.get('action')
        phone = (request.form.get('phone') or '').strip()
        prefill_phone = phone

        if not is_valid_phone(phone):
            flash(PHONE_MESSAGE, "danger")
            show_register = (action == 'register')
            return render_template('customer_check.html', table=table, show_register=show_register, prefill_phone=prefill_phone)

        if action == 'lookup':
            customer = Customer.query.filter_by(phone=phone).first()
            if customer:
                tier_name = customer.reward_tier.tier_name if customer.reward_tier else 'Starter'
                flash(f"Customer found: {customer.name} ({tier_name} tier, {customer.total_points} pts).", "success")
                return redirect(url_for('orders.order_entry', table_id=table_id, customer_id=customer.customer_id))
            flash(f"No registered customer found with phone {phone}. Would they like to register?", "warning")
            show_register = True

        elif action == 'register':
            name = (request.form.get('name') or '').strip()
            if not name:
                flash("Customer name is required.", "danger")
                return render_template('customer_check.html', table=table, show_register=True, prefill_phone=prefill_phone)

            existing = Customer.query.filter_by(phone=phone).first()
            if existing:
                tier_name = existing.reward_tier.tier_name if existing.reward_tier else 'Starter'
                flash(f"Customer already registered: {existing.name} ({tier_name} tier, {existing.total_points} pts).", "info")
                return redirect(url_for('orders.order_entry', table_id=table_id, customer_id=existing.customer_id))

            try:
                new_customer = Customer(tier_id=1, name=name, phone=phone, total_points=0)
                db.session.add(new_customer)
                db.session.commit()
                flash(f"Customer {new_customer.name} registered (Starter tier, 0 pts)!", "success")
                return redirect(url_for('orders.order_entry', table_id=table_id, customer_id=new_customer.customer_id))
            except Exception as e:
                db.session.rollback()
                flash(f"Error registering customer: {str(e)}", "danger")
                show_register = True

    return render_template('customer_check.html', table=table, show_register=show_register, prefill_phone=prefill_phone)


@orders_bp.route('/entry/<int:table_id>')
@login_required
def order_entry(table_id):
    # Security: Verify table belongs to this branch
    table = DiningTable.query.get_or_404(table_id)
    if table.branch_id != session.get('branch_id'):
        flash("Unauthorized access to table.", "danger")
        return redirect(url_for('orders.table_map'))

    # Fetch active order for this table if exists (Dine-In only; Takeaway always starts fresh)
    if table.table_state == 'Virtual':
        active_order = None
    else:
        active_order = Order.query.filter_by(table_id=table_id).filter(Order.order_state != 'Completed').order_by(Order.order_id.desc()).first()

    customer_id = request.args.get('customer_id', type=int)
    is_guest = request.args.get('guest', type=int) == 1

    # For a new order, ask whether the customer is registered / wants to register first
    if not active_order and not customer_id and not is_guest:
        return redirect(url_for('orders.customer_check', table_id=table_id))

    customer = None
    if customer_id:
        customer = Customer.query.get(customer_id)
    elif active_order and active_order.customer_id:
        customer = active_order.customer

    menu_items = MenuItem.query.all()
    
    return render_template('order_entry.html', table=table, menu_items=menu_items, active_order=active_order, customer=customer)

@orders_bp.route('/kitchen')
@login_required
def kitchen_display():
    # Managers, Assistants, and Chefs can see Kitchen Display
    if session.get('role_id') not in [1, 2, 3, 4]: 
        flash("Unauthorized access.", "danger")
        return redirect(url_for('index'))
        
    branch_id = session.get('branch_id')
    
    # Fetch orders that are Pending or Preparing for this branch
    active_orders = Order.query.filter(
        Order.branch_id == branch_id,
        Order.order_state.in_(['Pending', 'Preparing'])
    ).order_by(Order.order_timestamp.asc()).all()
    
    return render_template('kitchen_display.html', orders=active_orders)

# --- API Endpoints for AJAX ---

@orders_bp.route('/api/menu/<int:item_id>/ingredients')
@login_required
def get_item_ingredients(item_id):
    """
    Returns ingredients for a menu item along with their valid substitutions,
    sourced exclusively from MENU_INGREDIENT_SUBSTITUTION for accuracy.
    """
    recipes = Recipe.query.filter_by(menu_item_id=item_id).all()
    ingredients = []
    for r in recipes:
        ing = IngredientCatalog.query.get(r.ingredient_id)

        # Query ONLY valid substitutions for THIS specific dish from the new table
        sub_rules = MenuIngredientSubstitution.query.filter_by(
            menu_item_id=item_id,
            original_ingredient_id=ing.ingredient_id
        ).all()

        substitutes = [{
            'substitution_id': s.substitution_id,
            'id':              s.replacement_ingredient_id,
            'name':            s.replacement_ingredient.ingredient_name,
            'extra_cost':      float(s.extra_cost)
        } for s in sub_rules]

        ingredients.append({
            'recipe_id':     r.recipe_id,
            'ingredient_id': ing.ingredient_id,
            'name':          ing.ingredient_name,
            'substitutes':   substitutes
        })
    return jsonify(ingredients)

@orders_bp.route('/api/place_order', methods=['POST'])
@login_required
def place_order():
    data = request.json
    table_id = data.get('table_id')
    cart = data.get('cart', [])
    
    if not cart:
        return jsonify({'status': 'error', 'message': 'Cart is empty'})

    shortage = find_stock_shortage(session.get('branch_id'), cart)
    if shortage:
        return jsonify({'status': 'error', 'message': shortage})

    try:
        # Check for existing pending order (only for Dine-In)
        table = DiningTable.query.get(table_id)
        if table.table_state == 'Virtual':
            order = None # Always create a new order for Takeaway
        else:
            order = Order.query.filter_by(table_id=table_id).filter(Order.order_state != 'Completed').order_by(Order.order_id.desc()).first()
        
        # New items on an open order send it back to the kitchen queue
        if order:
            order.order_state = 'Pending'

        # If no order exists, create one
        if not order:
            order = Order(
                table_id=table_id,
                staff_id=current_user.staff_id,
                branch_id=session.get('branch_id'),
                customer_id=data.get('customer_id') or None,
                order_state='Pending',
                order_type='Takeaway' if DiningTable.query.get(table_id).table_state == 'Virtual' else 'Dine-In'
            )
            db.session.add(order)
            db.session.flush() # Get order_id
            
            # Update table state if dine-in
            if order.order_type == 'Dine-In':
                table = DiningTable.query.get(table_id)
                table.table_state = 'Occupied'
                
        # Add items and modifications
        for item in cart:
            menu_item = MenuItem.query.get(item['menu_item_id'])
            order_item = OrderItem(
                order_id=order.order_id,
                menu_item_id=menu_item.menu_item_id,
                quantity=item['quantity'],
                unit_price=menu_item.base_price
            )
            db.session.add(order_item)
            db.session.flush()
            
            # Handle modifications — validate each swap against MENU_INGREDIENT_SUBSTITUTION
            for mod in item.get('modifications', []):
                menu_item_id_for_mod = item['menu_item_id']

                # Integrity check: only accept swaps that exist in the substitution table
                rule = MenuIngredientSubstitution.query.filter_by(
                    menu_item_id=menu_item_id_for_mod,
                    original_ingredient_id=mod['removed_id'],
                    replacement_ingredient_id=mod['added_id']
                ).first()

                if not rule:
                    # Silently skip invalid swaps — they should never arrive from our UI
                    continue

                # Use extra_cost from the authoritative DB table, not the client
                extra_cost = float(rule.extra_cost) * item['quantity']

                modification = OrderItemModification(
                    order_item_id=order_item.order_item_id,
                    removed_ingredient_id=rule.original_ingredient_id,
                    added_ingredient_id=rule.replacement_ingredient_id,
                    mod_quantity=item['quantity'],
                    extra_cost=extra_cost
                )
                db.session.add(modification)
                
        db.session.commit()
        return jsonify({'status': 'success', 'order_id': order.order_id})
        
    except Exception as e:
        db.session.rollback()
        return jsonify({'status': 'error', 'message': str(e)})

@orders_bp.route('/api/update_state/<int:order_id>', methods=['POST'])
@login_required
def update_order_state(order_id):
    # Managers, Assistants, Chefs, and Waiters can update state
    if session.get('role_id') not in [1, 2, 3, 4, 5]:
        return jsonify({'status': 'error', 'message': 'Unauthorized'})
        
    data = request.json
    new_state = data.get('state')
    
    order = Order.query.get_or_404(order_id)
    order.order_state = new_state
    
    # If order is served, table might still be occupied until payment
    
    db.session.commit()
    return jsonify({'status': 'success'})


@orders_bp.route('/menu', methods=['GET'])
@login_required
def manage_menu():
    if session.get('role_id') not in [1, 2]:
        flash("You do not have permission to manage the menu.", "danger")
        return redirect(url_for('index'))

    dishes = MenuItem.query.order_by(MenuItem.item_name).all()
    ingredients = IngredientCatalog.query.order_by(IngredientCatalog.ingredient_name).all()
    suppliers = Supplier.query.order_by(Supplier.supplier_name).all()
    ing_by_id = {i.ingredient_id: i for i in ingredients}

    recipes_by_dish = {}
    for r in Recipe.query.all():
        ing = ing_by_id.get(r.ingredient_id)
        if ing:
            recipes_by_dish.setdefault(r.menu_item_id, []).append({
                'name': ing.ingredient_name,
                'qty': float(r.default_quantity),
                'unit': ing.measurement_unit
            })

    return render_template('menu_manage.html', dishes=dishes, ingredients=ingredients, suppliers=suppliers, recipes_by_dish=recipes_by_dish)


@orders_bp.route('/menu/add', methods=['POST'])
@login_required
def add_dish():
    if session.get('role_id') not in [1, 2]:
        flash("You do not have permission to add dishes.", "danger")
        return redirect(url_for('index'))

    item_name = (request.form.get('item_name') or '').strip()
    try:
        base_price = Decimal(request.form.get('base_price', '')).quantize(Decimal('0.01'))
    except (ValueError, InvalidOperation):
        flash("Enter a valid base price.", "danger")
        return redirect(url_for('orders.manage_menu'))

    if not item_name or base_price <= 0:
        flash("Dish name and a positive price are required.", "danger")
        return redirect(url_for('orders.manage_menu'))

    existing = MenuItem.query.filter(db.func.lower(MenuItem.item_name) == item_name.lower()).first()
    if existing:
        flash(f"Dish '{existing.item_name}' already exists in the menu.", "warning")
        return redirect(url_for('orders.manage_menu'))

    ing_ids = request.form.getlist('ingredient_id[]')
    new_ing_names = request.form.getlist('new_ingredient_name[]')
    new_ing_units = request.form.getlist('new_ingredient_unit[]')
    new_ing_thresholds = request.form.getlist('new_ingredient_threshold[]')
    qtys = request.form.getlist('default_quantity[]')
    initial_stocks = request.form.getlist('initial_stock[]')
    supplier_ids = request.form.getlist('supplier_id[]')

    branch_id = session.get('branch_id')
    default_supplier = Supplier.query.order_by(Supplier.supplier_id).first()

    try:
        dish = MenuItem(item_name=item_name, base_price=base_price)
        db.session.add(dish)
        db.session.flush()

        inventory_record = BranchInventory.query.filter_by(branch_id=branch_id).first()
        if not inventory_record:
            inventory_record = BranchInventory(branch_id=branch_id, last_updated=datetime.now())
            db.session.add(inventory_record)
            db.session.flush()

        seen_ings = set()
        added_to_inv = []
        row_count = max(len(ing_ids), len(new_ing_names), len(qtys))
        for idx in range(row_count):
            raw_ing = ing_ids[idx] if idx < len(ing_ids) else ''
            raw_new_name = (new_ing_names[idx] if idx < len(new_ing_names) else '').strip()
            raw_unit = (new_ing_units[idx] if idx < len(new_ing_units) else '').strip() or 'kg'
            raw_thresh = (new_ing_thresholds[idx] if idx < len(new_ing_thresholds) else '').strip() or '5'
            raw_qty = (qtys[idx] if idx < len(qtys) else '').strip()
            raw_stock = (initial_stocks[idx] if idx < len(initial_stocks) else '').strip() or '0'
            raw_sup = (supplier_ids[idx] if idx < len(supplier_ids) else '').strip()

            if not raw_qty or (not raw_ing and not raw_new_name):
                continue

            qty = Decimal(raw_qty).quantize(Decimal('0.01'))
            if qty <= 0:
                continue

            if raw_ing == '__new__' or (not raw_ing and raw_new_name):
                if not raw_new_name:
                    continue
                ingredient = IngredientCatalog.query.filter(
                    db.func.lower(IngredientCatalog.ingredient_name) == raw_new_name.lower()
                ).first()
                if not ingredient:
                    thresh = Decimal(raw_thresh).quantize(Decimal('0.01'))
                    ingredient = IngredientCatalog(
                        ingredient_name=raw_new_name,
                        measurement_unit=raw_unit,
                        global_min_threshold=max(Decimal('0.00'), thresh)
                    )
                    db.session.add(ingredient)
                    db.session.flush()
            else:
                ingredient = IngredientCatalog.query.get(int(raw_ing))
                if not ingredient:
                    continue

            if ingredient.ingredient_id in seen_ings:
                continue
            seen_ings.add(ingredient.ingredient_id)

            db.session.add(Recipe(menu_item_id=dish.menu_item_id, ingredient_id=ingredient.ingredient_id, default_quantity=qty))

            # Ensure this ingredient is also tracked in the branch's inventory
            inv_item = InventoryItem.query.filter_by(
                inventory_id=inventory_record.inventory_id,
                ingredient_id=ingredient.ingredient_id
            ).first()
            if not inv_item:
                sup_id = int(raw_sup) if raw_sup else (default_supplier.supplier_id if default_supplier else None)
                if sup_id is not None:
                    stock_qty = max(Decimal('0.00'), Decimal(raw_stock).quantize(Decimal('0.01')))
                    db.session.add(InventoryItem(
                        inventory_id=inventory_record.inventory_id,
                        ingredient_id=ingredient.ingredient_id,
                        supplier_id=sup_id,
                        quantity_on_hand=stock_qty
                    ))
                    inventory_record.last_updated = datetime.now()
                    added_to_inv.append(ingredient.ingredient_name)

        # Save optional dish photo matching order_entry.html's naming convention
        dish_image = request.files.get('dish_image')
        if dish_image and dish_image.filename:
            slug = re.sub(r'[^a-z0-9-]+', '-', item_name.split('(')[0].strip().lower()).strip('-')
            if slug:
                dishes_dir = os.path.join(current_app.static_folder, 'images', 'dishes')
                os.makedirs(dishes_dir, exist_ok=True)
                dish_image.save(os.path.join(dishes_dir, f"{slug}.jpg"))

        db.session.commit()
        inv_msg = f" Added to branch inventory: {', '.join(added_to_inv)}." if added_to_inv else ""
        flash(f"Added dish '{dish.item_name}' (PKR {dish.base_price}) to the menu.{inv_msg}", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Error adding dish: {str(e)}", "danger")

    return redirect(url_for('orders.manage_menu'))


@orders_bp.route('/menu/delete/<int:menu_item_id>', methods=['POST'])
@login_required
def delete_dish(menu_item_id):
    if session.get('role_id') not in [1, 2]:
        flash("You do not have permission to delete dishes.", "danger")
        return redirect(url_for('index'))

    dish = MenuItem.query.get_or_404(menu_item_id)

    if OrderItem.query.filter_by(menu_item_id=menu_item_id).first():
        flash(f"Cannot delete '{dish.item_name}' because it has already been ordered in past or active orders.", "warning")
        return redirect(url_for('orders.manage_menu'))

    try:
        Recipe.query.filter_by(menu_item_id=menu_item_id).delete()
        MenuIngredientSubstitution.query.filter_by(menu_item_id=menu_item_id).delete()
        dish_name = dish.item_name
        db.session.delete(dish)
        db.session.commit()
        flash(f"Deleted dish '{dish_name}' from the menu. Its ingredients remain in inventory.", "success")
    except Exception as e:
        db.session.rollback()
        flash(f"Error deleting dish: {str(e)}", "danger")

    return redirect(url_for('orders.manage_menu'))
