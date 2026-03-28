"""
Donor Routes
Handles all donor-related operations
"""

from flask import Blueprint, request, render_template, redirect, url_for, flash, jsonify
from app.models.donor import DonorModel
from app.models.blood_unit import BloodUnitModel
from app.routes.auth import login_required, staff_required

donor_bp = Blueprint('donor', __name__)


@donor_bp.route('/')
@login_required
def index():
    """List all donors"""
    donors = DonorModel.get_all()
    return render_template('donor/index.html', donors=donors)


@donor_bp.route('/create', methods=['GET', 'POST'])
@staff_required
def create():
    """Register a new donor"""
    if request.method == 'POST':
        try:
            data = {
                'national_id': request.form.get('national_id'),
                'first_name': request.form.get('first_name'),
                'last_name': request.form.get('last_name'),
                'date_of_birth': request.form.get('date_of_birth'),
                'gender': request.form.get('gender'),
                'blood_group_id': request.form.get('blood_group_id'),
                'phone': request.form.get('phone'),
                'email': request.form.get('email') or None,
                'address': request.form.get('address'),
                'city': request.form.get('city'),
                'weight': float(request.form.get('weight', 0))
            }
            
            # Validate required fields
            required_fields = ['national_id', 'first_name', 'last_name', 
                             'date_of_birth', 'gender', 'blood_group_id', 
                             'phone', 'address', 'city', 'weight']
            for field in required_fields:
                if not data.get(field):
                    flash(f'{field.replace("_", " ").title()} is required.', 'danger')
                    blood_groups = BloodUnitModel.get_all_blood_groups()
                    return render_template('donor/create.html', blood_groups=blood_groups)
            
            # Check if national ID already exists
            existing = DonorModel.get_by_national_id(data['national_id'])
            if existing:
                flash('A donor with this National ID already exists.', 'danger')
                blood_groups = BloodUnitModel.get_all_blood_groups()
                return render_template('donor/create.html', blood_groups=blood_groups)
            
            # Create donor
            donor_id = DonorModel.create(data)
            flash(f'Donor registered successfully! ID: {donor_id}', 'success')
            return redirect(url_for('donor.view', donor_id=donor_id))
            
        except ValueError as e:
            flash(f'Invalid input: {str(e)}', 'danger')
        except Exception as e:
            flash(f'Error creating donor: {str(e)}', 'danger')
    
    blood_groups = BloodUnitModel.get_all_blood_groups()
    return render_template('donor/create.html', blood_groups=blood_groups)


@donor_bp.route('/<int:donor_id>')
@login_required
def view(donor_id):
    """View donor details"""
    donor = DonorModel.get_by_id(donor_id)
    if not donor:
        flash('Donor not found.', 'danger')
        return redirect(url_for('donor.index'))
    
    # Get donation history
    donations = DonorModel.get_donation_history(donor_id)
    
    # Check current eligibility
    is_eligible, eligibility_message = DonorModel.check_eligibility(donor_id)
    
    return render_template('donor/view.html', 
                          donor=donor, 
                          donations=donations,
                          is_eligible=is_eligible,
                          eligibility_message=eligibility_message)


@donor_bp.route('/<int:donor_id>/edit', methods=['GET', 'POST'])
@staff_required
def edit(donor_id):
    """Edit donor information"""
    donor = DonorModel.get_by_id(donor_id)
    if not donor:
        flash('Donor not found.', 'danger')
        return redirect(url_for('donor.index'))
    
    if request.method == 'POST':
        try:
            data = {
                'national_id': request.form.get('national_id'),
                'first_name': request.form.get('first_name'),
                'last_name': request.form.get('last_name'),
                'date_of_birth': request.form.get('date_of_birth'),
                'gender': request.form.get('gender'),
                'blood_group_id': request.form.get('blood_group_id'),
                'phone': request.form.get('phone'),
                'email': request.form.get('email') or None,
                'address': request.form.get('address'),
                'city': request.form.get('city'),
                'weight': float(request.form.get('weight', 0)),
                'is_eligible': request.form.get('is_eligible') == '1'
            }
            
            DonorModel.update(donor_id, data)
            flash('Donor information updated successfully.', 'success')
            return redirect(url_for('donor.view', donor_id=donor_id))
            
        except Exception as e:
            flash(f'Error updating donor: {str(e)}', 'danger')
    
    blood_groups = BloodUnitModel.get_all_blood_groups()
    return render_template('donor/edit.html', donor=donor, blood_groups=blood_groups)


@donor_bp.route('/<int:donor_id>/delete', methods=['POST'])
@staff_required
def delete(donor_id):
    """Delete a donor (only if no donations)"""
    try:
        # Check if donor has donations
        donor = DonorModel.get_by_id(donor_id)
        if donor and donor['total_donations'] > 0:
            flash('Cannot delete donor with donation history.', 'danger')
            return redirect(url_for('donor.view', donor_id=donor_id))
        
        DonorModel.delete(donor_id)
        flash('Donor deleted successfully.', 'success')
        return redirect(url_for('donor.index'))
        
    except Exception as e:
        flash(f'Error deleting donor: {str(e)}', 'danger')
        return redirect(url_for('donor.view', donor_id=donor_id))


@donor_bp.route('/search')
@login_required
def search():
    """Search donors"""
    query = request.args.get('q', '')
    if query:
        donors = DonorModel.search(query)
    else:
        donors = []
    
    # If AJAX request, return JSON
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return jsonify([{
            'donor_id': d['donor_id'],
            'full_name': f"{d['first_name']} {d['last_name']}",
            'national_id': d['national_id'],
            'blood_group': d['blood_group']
        } for d in donors])
    
    return render_template('donor/search.html', donors=donors, query=query)


@donor_bp.route('/eligible')
@login_required
def eligible():
    """List eligible donors"""
    donors = DonorModel.get_eligible_donors()
    return render_template('donor/eligible.html', donors=donors)


@donor_bp.route('/<int:donor_id>/check-eligibility')
@login_required
def check_eligibility(donor_id):
    """Check donor eligibility (AJAX endpoint)"""
    is_eligible, message = DonorModel.check_eligibility(donor_id)
    return jsonify({
        'is_eligible': is_eligible,
        'message': message
    })
