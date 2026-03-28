"""
Hospital Routes
Handles hospital management operations
"""

from flask import Blueprint, request, render_template, redirect, url_for, flash, session
from app.models.hospital import HospitalModel
from app.routes.auth import login_required, admin_required

hospital_bp = Blueprint('hospital', __name__)


@hospital_bp.route('/')
@login_required
def index():
    """List all hospitals"""
    hospitals = HospitalModel.get_all()
    return render_template('hospital/index.html', hospitals=hospitals)


@hospital_bp.route('/<int:hospital_id>')
@login_required
def view(hospital_id):
    """View hospital details"""
    hospital = HospitalModel.get_by_id(hospital_id)
    if not hospital:
        flash('Hospital not found.', 'danger')
        return redirect(url_for('hospital.index'))
    
    # Get request history
    requests = HospitalModel.get_request_history(hospital_id)
    
    return render_template('hospital/view.html', 
                          hospital=hospital, 
                          requests=requests)


@hospital_bp.route('/create', methods=['GET', 'POST'])
@admin_required
def create():
    """Register a new hospital (admin only)"""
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
                    return render_template('hospital/create.html')
            
            hospital_id = HospitalModel.create(data)
            flash(f'Hospital registered successfully! ID: {hospital_id}', 'success')
            return redirect(url_for('hospital.view', hospital_id=hospital_id))
            
        except Exception as e:
            flash(f'Error creating hospital: {str(e)}', 'danger')
    
    return render_template('hospital/create.html')


@hospital_bp.route('/<int:hospital_id>/edit', methods=['GET', 'POST'])
@admin_required
def edit(hospital_id):
    """Edit hospital information"""
    hospital = HospitalModel.get_by_id(hospital_id)
    if not hospital:
        flash('Hospital not found.', 'danger')
        return redirect(url_for('hospital.index'))
    
    if request.method == 'POST':
        try:
            data = {
                'hospital_name': request.form.get('hospital_name'),
                'address': request.form.get('address'),
                'city': request.form.get('city'),
                'phone': request.form.get('phone'),
                'contact_person': request.form.get('contact_person'),
                'is_active': request.form.get('is_active') == 'on'
            }
            
            HospitalModel.update(hospital_id, data)
            flash('Hospital information updated successfully.', 'success')
            return redirect(url_for('hospital.view', hospital_id=hospital_id))
            
        except Exception as e:
            flash(f'Error updating hospital: {str(e)}', 'danger')
    
    return render_template('hospital/edit.html', hospital=hospital)


@hospital_bp.route('/<int:hospital_id>/deactivate', methods=['POST'])
@admin_required
def deactivate(hospital_id):
    """Deactivate a hospital"""
    try:
        HospitalModel.deactivate(hospital_id)
        flash('Hospital deactivated successfully.', 'info')
    except Exception as e:
        flash(f'Error: {str(e)}', 'danger')
    
    return redirect(url_for('hospital.view', hospital_id=hospital_id))


@hospital_bp.route('/<int:hospital_id>/activate', methods=['POST'])
@admin_required
def activate(hospital_id):
    """Activate a hospital"""
    try:
        HospitalModel.activate(hospital_id)
        flash('Hospital activated successfully.', 'success')
    except Exception as e:
        flash(f'Error: {str(e)}', 'danger')
    
    return redirect(url_for('hospital.view', hospital_id=hospital_id))
