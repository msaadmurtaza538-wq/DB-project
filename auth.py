from flask import Blueprint, render_template, redirect, url_for, flash, request, session
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import check_password_hash
from models import Staff, db

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index')) # We will create a dashboard route later

    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        branch_id = request.form.get('branch_id')

        user = Staff.query.filter_by(username=username).first()
        
        # The database stores only a hash of the password, never the password itself.
        if user and check_password_hash(user.password_hash, password):
            # Verify Branch ID
            if str(user.branch_id) != str(branch_id):
                flash(f'Access Denied: You are not authorized for Branch {branch_id}.', 'danger')
                return redirect(url_for('auth.login'))

            # Restrict login to Management, Chefs, Waiters, and Cashiers
            if user.role_id not in [1, 2, 3, 4, 5, 6]:
                flash('Access Denied: You do not have permission to log in here.', 'danger')
                return redirect(url_for('auth.login'))
                
            login_user(user)
            # Store branch_id and role_id in session as requested
            session['branch_id'] = user.branch_id
            session['role_id'] = user.role_id
            flash('Logged in successfully.', 'success')
            return redirect(url_for('index'))
        else:
            flash('Invalid username or password.', 'danger')

    return render_template('login.html')

@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    session.pop('branch_id', None)
    session.pop('role_id', None)
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.login'))
