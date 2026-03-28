"""
Authentication Routes
Handles login, logout, and session management for Staff and Hospitals
"""

from flask import Blueprint, request, render_template, redirect, url_for, session, flash
from functools import wraps
from app.models.staff import StaffModel
from app.models.hospital import HospitalModel

auth_bp = Blueprint('auth', __name__)


def login_required(f):
    """Decorator to require login for routes"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login to access this page.', 'warning')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function


def admin_required(f):
    """Decorator to require admin role"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login to access this page.', 'warning')
            return redirect(url_for('auth.login'))
        if session.get('role') != 'Admin':
            flash('Admin access required.', 'danger')
            return redirect(url_for('dashboard.index'))
        return f(*args, **kwargs)
    return decorated_function


def staff_required(f):
    """Decorator to require staff login (not hospital)"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login to access this page.', 'warning')
            return redirect(url_for('auth.login'))
        if session.get('user_type') != 'staff':
            flash('Staff access required.', 'danger')
            return redirect(url_for('dashboard.index'))
        return f(*args, **kwargs)
    return decorated_function


@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    """Handle user login"""
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        user_type = request.form.get('user_type', 'staff')
        
        if not email or not password:
            flash('Please enter email and password.', 'danger')
            return render_template('auth/login.html')
        
        if user_type == 'staff':
            # Staff/Admin login
            user = StaffModel.verify_password(email, password)
            if user:
                session['user_id'] = user['staff_id']
                session['user_name'] = f"{user['first_name']} {user['last_name']}"
                session['email'] = user['email']
                session['role'] = user['role']
                session['user_type'] = 'staff'
                flash(f'Welcome back, {user["first_name"]}!', 'success')
                return redirect(url_for('dashboard.index'))
        else:
            # Hospital login
            user = HospitalModel.verify_password(email, password)
            if user:
                session['user_id'] = user['hospital_id']
                session['user_name'] = user['hospital_name']
                session['email'] = user['email']
                session['role'] = 'Hospital'
                session['user_type'] = 'hospital'
                flash(f'Welcome back, {user["hospital_name"]}!', 'success')
                return redirect(url_for('dashboard.hospital_dashboard'))
        
        flash('Invalid email or password.', 'danger')
    
    return render_template('auth/login.html')


@auth_bp.route('/logout')
def logout():
    """Handle user logout"""
    session.clear()
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.login'))


@auth_bp.route('/demo')
def demo_login():
    """Demo login - bypasses database for frontend preview"""
    user_type = request.args.get('type', 'staff')
    
    if user_type == 'hospital':
        session['user_id'] = 1
        session['user_name'] = 'City General Hospital'
        session['email'] = 'demo@hospital.com'
        session['role'] = 'Hospital'
        session['user_type'] = 'hospital'
        flash('Demo Mode: Logged in as Hospital', 'info')
        return redirect(url_for('dashboard.hospital_dashboard'))
    else:
        session['user_id'] = 1
        session['user_name'] = 'Admin User'
        session['email'] = 'admin@bloodbank.com'
        session['role'] = 'Admin'
        session['user_type'] = 'staff'
        flash('Demo Mode: Logged in as Staff/Admin', 'info')
        return redirect(url_for('dashboard.index'))


@auth_bp.route('/register-hospital', methods=['GET', 'POST'])
def register_hospital():
    """Handle hospital registration"""
    if request.method == 'POST':
        try:
            data = {
                'hospital_name': request.form.get('hospital_name'),
                'license_number': request.form.get('license_number'),
                'address': request.form.get('address'),
                'city': request.form.get('city'),
                'phone': request.form.get('phone'),
                'email': request.form.get('email'),
                'contact_person': request.form.get('contact_person'),
                'password': request.form.get('password')
            }
            
            # Validate required fields
            for key, value in data.items():
                if not value:
                    flash(f'{key.replace("_", " ").title()} is required.', 'danger')
                    return render_template('auth/register_hospital.html')
            
            # Create hospital
            hospital_id = HospitalModel.create(data)
            flash('Hospital registered successfully! Please login.', 'success')
            return redirect(url_for('auth.login'))
            
        except Exception as e:
            flash(f'Registration failed: {str(e)}', 'danger')
    
    return render_template('auth/register_hospital.html')


@auth_bp.route('/profile')
@login_required
def profile():
    """View user profile"""
    if session.get('user_type') == 'staff':
        user = StaffModel.get_by_id(session['user_id'])
    else:
        user = HospitalModel.get_by_id(session['user_id'])
    
    return render_template('auth/profile.html', user=user)


@auth_bp.route('/change-password', methods=['GET', 'POST'])
@login_required
def change_password():
    """Change user password"""
    if request.method == 'POST':
        current_password = request.form.get('current_password')
        new_password = request.form.get('new_password')
        confirm_password = request.form.get('confirm_password')
        
        if new_password != confirm_password:
            flash('New passwords do not match.', 'danger')
            return render_template('auth/change_password.html')
        
        if len(new_password) < 6:
            flash('Password must be at least 6 characters.', 'danger')
            return render_template('auth/change_password.html')
        
        # Verify current password and update
        if session.get('user_type') == 'staff':
            user = StaffModel.verify_password(session['email'], current_password)
            if user:
                StaffModel.update_password(session['user_id'], new_password)
                flash('Password updated successfully.', 'success')
                return redirect(url_for('auth.profile'))
        else:
            user = HospitalModel.verify_password(session['email'], current_password)
            if user:
                HospitalModel.update_password(session['user_id'], new_password)
                flash('Password updated successfully.', 'success')
                return redirect(url_for('auth.profile'))
        
        flash('Current password is incorrect.', 'danger')
    
    return render_template('auth/change_password.html')
