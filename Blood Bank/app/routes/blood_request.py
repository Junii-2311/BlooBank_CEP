"""
Blood Request Routes
Handles blood requests from hospitals
"""

from flask import Blueprint, request, render_template, redirect, url_for, flash, session
from app.models.blood_request import BloodRequestModel
from app.models.blood_unit import BloodUnitModel
from app.models.inventory import InventoryModel
from app.routes.auth import login_required, staff_required

blood_request_bp = Blueprint('blood_request', __name__)


@blood_request_bp.route('/')
@login_required
def index():
    """List all blood requests"""
    if session.get('user_type') == 'hospital':
        # Hospital sees only their requests
        requests = BloodRequestModel.get_by_hospital(session['user_id'])
    else:
        # Staff sees all requests
        requests = BloodRequestModel.get_all()
    
    return render_template('blood_request/index.html', requests=requests)


@blood_request_bp.route('/pending')
@staff_required
def pending():
    """List pending blood requests"""
    requests = BloodRequestModel.get_pending()
    return render_template('blood_request/pending.html', requests=requests)


@blood_request_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    """Create a new blood request"""
    # Only hospitals can create requests
    if session.get('user_type') != 'hospital':
        flash('Only hospitals can create blood requests.', 'danger')
        return redirect(url_for('blood_request.index'))
    
    if request.method == 'POST':
        try:
            data = {
                'hospital_id': session['user_id'],
                'blood_group_id': request.form.get('blood_group_id'),
                'units_requested': int(request.form.get('units_requested') or 1),
                'priority': request.form.get('priority', 'Normal'),
                'patient_name': request.form.get('patient_name'),
                'patient_condition': request.form.get('patient_condition'),
                'required_by_date': request.form.get('required_by_date')
            }
            
            # Validate required fields
            if not data['blood_group_id'] or not data['patient_name'] or not data['required_by_date']:
                flash('Please fill all required fields.', 'danger')
                blood_groups = BloodUnitModel.get_all_blood_groups()
                return render_template('blood_request/create.html', blood_groups=blood_groups)
            
            request_id = BloodRequestModel.create(data)
            flash(f'Blood request submitted successfully! Request ID: {request_id}', 'success')
            return redirect(url_for('blood_request.view', request_id=request_id))
            
        except Exception as e:
            flash(f'Error creating request: {str(e)}', 'danger')
    
    blood_groups = BloodUnitModel.get_all_blood_groups()
    availability = BloodUnitModel.get_blood_availability()
    return render_template('blood_request/create.html', 
                          blood_groups=blood_groups,
                          availability=availability)


@blood_request_bp.route('/<int:request_id>')
@login_required
def view(request_id):
    """View blood request details"""
    blood_request = BloodRequestModel.get_by_id(request_id)
    if not blood_request:
        flash('Blood request not found.', 'danger')
        return redirect(url_for('blood_request.index'))
    
    # Check access for hospital users
    if session.get('user_type') == 'hospital':
        if blood_request['hospital_id'] != session['user_id']:
            flash('Access denied.', 'danger')
            return redirect(url_for('blood_request.index'))
    
    # Get available units for this blood group
    available_units = BloodUnitModel.get_available_by_blood_group(blood_request['blood_group_id'])
    
    return render_template('blood_request/view.html', 
                          request_data=blood_request,
                          available_units=available_units)


@blood_request_bp.route('/<int:request_id>/approve', methods=['POST'])
@staff_required
def approve(request_id):
    """Approve a blood request"""
    try:
        remarks = request.form.get('remarks')
        BloodRequestModel.approve(request_id, session['user_id'], remarks)
        flash('Blood request approved successfully.', 'success')
    except Exception as e:
        flash(f'Error: {str(e)}', 'danger')
    
    return redirect(url_for('blood_request.view', request_id=request_id))


@blood_request_bp.route('/<int:request_id>/reject', methods=['POST'])
@staff_required
def reject(request_id):
    """Reject a blood request"""
    try:
        remarks = request.form.get('remarks')
        BloodRequestModel.reject(request_id, session['user_id'], remarks)
        flash('Blood request rejected.', 'info')
    except Exception as e:
        flash(f'Error: {str(e)}', 'danger')
    
    return redirect(url_for('blood_request.view', request_id=request_id))


@blood_request_bp.route('/<int:request_id>/fulfill', methods=['POST'])
@staff_required
def fulfill(request_id):
    """Issue blood units to fulfill a request"""
    try:
        units_to_issue = int(request.form.get('units_to_issue') or 1)
        blood_request = BloodRequestModel.get_by_id(request_id)
        
        if not blood_request:
            flash('Request not found.', 'danger')
            return redirect(url_for('blood_request.index'))
        
        # Get available units
        available_units = BloodUnitModel.get_available_by_blood_group(blood_request['blood_group_id'])
        
        if len(available_units) < units_to_issue:
            flash(f'Only {len(available_units)} units available.', 'warning')
            return redirect(url_for('blood_request.view', request_id=request_id))
        
        # Issue the units (update status)
        issued_count = 0
        for i in range(min(units_to_issue, len(available_units))):
            BloodUnitModel.update_status(available_units[i]['unit_id'], 'Issued')
            issued_count += 1
        
        # Update inventory: decrement total units for this blood group
        InventoryModel.decrement(blood_request['blood_group_id'], issued_count)
        
        # Update request fulfilled count
        BloodRequestModel.fulfill_units(request_id, issued_count)
        
        flash(f'{issued_count} blood units issued successfully.', 'success')
        
    except Exception as e:
        flash(f'Error: {str(e)}', 'danger')
    
    return redirect(url_for('blood_request.view', request_id=request_id))


@blood_request_bp.route('/<int:request_id>/cancel', methods=['POST'])
@login_required
def cancel(request_id):
    """Cancel a blood request"""
    try:
        blood_request = BloodRequestModel.get_by_id(request_id)
        
        # Check access
        if session.get('user_type') == 'hospital':
            if blood_request['hospital_id'] != session['user_id']:
                flash('Access denied.', 'danger')
                return redirect(url_for('blood_request.index'))
        
        BloodRequestModel.cancel(request_id)
        flash('Blood request cancelled.', 'info')
        
    except Exception as e:
        flash(f'Error: {str(e)}', 'danger')
    
    return redirect(url_for('blood_request.index'))
