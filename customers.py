from flask import Blueprint, render_template, request, session, redirect, url_for, flash
from flask_login import login_required
import re

from models import db, Customer, RewardTier

customers_bp = Blueprint('customers', __name__, url_prefix='/customers')

PHONE_MESSAGE = "Phone number must be exactly 11 digits, numbers only (for example 03011234567)."


def is_valid_phone(phone):
    """A customer phone number is exactly 11 digits."""
    return bool(re.fullmatch(r'[0-9]{11}', phone or ''))

@customers_bp.route('/')
@login_required
def list_customers():
    customers = Customer.query.order_by(Customer.total_points.desc()).all()
    return render_template('customers_list.html', customers=customers)

@customers_bp.route('/register', methods=['GET', 'POST'])
@login_required
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        phone = (request.form.get('phone') or '').strip()

        if not is_valid_phone(phone):
            flash(PHONE_MESSAGE, "danger")
            return render_template('register_customer.html')

        # Check if phone already exists
        existing = Customer.query.filter_by(phone=phone).first()
        if existing:
            flash(f"Customer with phone {phone} already exists (Name: {existing.name}).", "warning")
            return redirect(url_for('customers.list_customers'))
            
        try:
            # Create new customer (default to Starter Tier 1)
            new_customer = Customer(
                tier_id=1,
                name=name,
                phone=phone,
                total_points=0
            )
            db.session.add(new_customer)
            db.session.commit()
            flash("Customer registered successfully!", "success")
            return redirect(url_for('customers.list_customers'))
        except Exception as e:
            db.session.rollback()
            flash(f"Error registering customer: {str(e)}", "danger")
            
    return render_template('register_customer.html')
