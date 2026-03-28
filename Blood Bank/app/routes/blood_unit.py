"""
Blood Unit Routes
Handles blood unit management and donation recording
"""

from flask import Blueprint, request, render_template, redirect, url_for, flash, jsonify, session
from app.models.blood_unit import BloodUnitModel
from app.models.donor import DonorModel
from app.models.staff import StaffModel
from app.models.inventory import InventoryModel
from app.routes.auth import login_required, staff_required
from app.database import Database

blood_unit_bp = Blueprint('blood_unit', __name__)


@blood_unit_bp.route('/')
@login_required
def index():
    """List all blood units"""
    blood_units = BloodUnitModel.get_all()
    return render_template('blood_unit/index.html', blood_units=blood_units)


@blood_unit_bp.route('/availability')
def availability():
    """Show blood availability (public page)"""
    availability = BloodUnitModel.get_blood_availability()
    return render_template('blood_unit/availability.html', availability=availability)


@blood_unit_bp.route('/donate', methods=['GET', 'POST'])
@staff_required
def record_donation():
    """Record a new blood donation"""
    if request.method == 'POST':
        try:
            donor_id = request.form.get('donor_id')
            
            # Verify donor eligibility
            is_eligible, message = DonorModel.check_eligibility(donor_id)
            if not is_eligible:
                flash(f'Donor not eligible: {message}', 'danger')
                donors = DonorModel.get_eligible_donors()
                blood_groups = BloodUnitModel.get_all_blood_groups()
                return render_template('blood_unit/donate.html', 
                                      donors=donors, 
                                      blood_groups=blood_groups)
            
            # Get donor's blood group
            donor = DonorModel.get_by_id(donor_id)
            
            # Create blood unit
            unit_data = {
                'donor_id': donor_id,
                'blood_group_id': donor['blood_group_id'],
                'collection_date': request.form.get('collection_date'),
                'volume_ml': int(request.form.get('volume_ml') or 450),
                'collected_by': session.get('user_id'),
                'storage_location': request.form.get('storage_location')
            }
            
            unit_id = BloodUnitModel.create(unit_data)
            
            # Update inventory count for this blood group
            InventoryModel.increment(donor['blood_group_id'])
            
            # Create donation record
            donation_query = """
                INSERT INTO DonationRecord (
                    donor_id, unit_id, donation_date, donation_time,
                    collected_by, donation_type, donor_weight,
                    blood_pressure, pulse_rate, remarks
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """
            donation_params = (
                donor_id,
                unit_id,
                request.form.get('collection_date'),
                request.form.get('donation_time'),
                session.get('user_id'),
                request.form.get('donation_type', 'Voluntary'),
                float(request.form.get('donor_weight') or donor['weight']),
                request.form.get('blood_pressure') or None,
                int(request.form.get('pulse_rate') or 0),
                request.form.get('remarks')
            )
            Database.execute_insert(donation_query, donation_params)
            
            # Create initial test report (pending)
            test_query = """
                INSERT INTO TestReport (unit_id, tested_by, test_date)
                VALUES (?, ?, ?)
            """
            Database.execute_insert(test_query, (
                unit_id, 
                session.get('user_id'),
                request.form.get('collection_date')
            ))
            
            # Update donor's last donation date and mark ineligible (90-day cooldown)
            donor_update_query = """
                UPDATE Donor SET 
                    last_donation_date = ?,
                    is_eligible = 0
                WHERE donor_id = ?
            """
            Database.execute_update(donor_update_query, (
                request.form.get('collection_date'),
                donor_id
            ))
            
            flash(f'Blood donation recorded successfully! Unit ID: {unit_id}', 'success')
            return redirect(url_for('blood_unit.view', unit_id=unit_id))
            
        except Exception as e:
            flash(f'Error recording donation: {str(e)}', 'danger')
    
    donors = DonorModel.get_eligible_donors()
    blood_groups = BloodUnitModel.get_all_blood_groups()
    return render_template('blood_unit/donate.html', 
                          donors=donors, 
                          blood_groups=blood_groups)


@blood_unit_bp.route('/<int:unit_id>')
@login_required
def view(unit_id):
    """View blood unit details"""
    unit = BloodUnitModel.get_by_id(unit_id)
    if not unit:
        flash('Blood unit not found.', 'danger')
        return redirect(url_for('blood_unit.index'))
    
    # Get test report
    test_query = "SELECT * FROM TestReport WHERE unit_id = ?"
    test_report = Database.execute_query(test_query, (unit_id,), fetch_one=True)
    
    return render_template('blood_unit/view.html', 
                          unit=unit, 
                          test_report=test_report)


@blood_unit_bp.route('/<int:unit_id>/update-status', methods=['POST'])
@staff_required
def update_status(unit_id):
    """Update blood unit status"""
    try:
        new_status = request.form.get('status')
        BloodUnitModel.update_status(unit_id, new_status)
        flash(f'Blood unit status updated to {new_status}.', 'success')
    except ValueError as e:
        flash(str(e), 'danger')
    except Exception as e:
        flash(f'Error updating status: {str(e)}', 'danger')
    
    return redirect(url_for('blood_unit.view', unit_id=unit_id))


@blood_unit_bp.route('/<int:unit_id>/test', methods=['GET', 'POST'])
@staff_required
def enter_test_results(unit_id):
    """Enter test results for a blood unit"""
    unit = BloodUnitModel.get_by_id(unit_id)
    if not unit:
        flash('Blood unit not found.', 'danger')
        return redirect(url_for('blood_unit.index'))
    
    # Get existing test report
    test_query = "SELECT * FROM TestReport WHERE unit_id = ?"
    test_report = Database.execute_query(test_query, (unit_id,), fetch_one=True)
    
    if request.method == 'POST':
        try:
            update_query = """
                UPDATE TestReport SET
                    hiv_test = ?,
                    hepatitis_b_test = ?,
                    hepatitis_c_test = ?,
                    syphilis_test = ?,
                    malaria_test = ?,
                    blood_pressure = ?,
                    hemoglobin_level = ?,
                    remarks = ?,
                    test_date = CAST(GETDATE() AS DATE),
                    tested_by = ?
                WHERE unit_id = ?
            """
            params = (
                request.form.get('hiv_test'),
                request.form.get('hepatitis_b_test'),
                request.form.get('hepatitis_c_test'),
                request.form.get('syphilis_test'),
                request.form.get('malaria_test'),
                request.form.get('blood_pressure'),
                float(request.form.get('hemoglobin_level') or 0) or None,
                request.form.get('remarks'),
                session.get('user_id'),
                unit_id
            )
            Database.execute_update(update_query, params)
            
            # Compute overall result: Pass if all tests are Negative
            test_results = [
                request.form.get('hiv_test'),
                request.form.get('hepatitis_b_test'),
                request.form.get('hepatitis_c_test'),
                request.form.get('syphilis_test'),
                request.form.get('malaria_test')
            ]
            
            if all(r == 'Negative' for r in test_results if r):
                overall_result = 'Pass'
                new_status = 'Available'
            elif any(r == 'Positive' for r in test_results if r):
                overall_result = 'Fail'
                new_status = 'Rejected'
            else:
                overall_result = 'Pending'
                new_status = 'Testing'
            
            # Update overall result in test report
            Database.execute_update(
                "UPDATE TestReport SET overall_result = ? WHERE unit_id = ?",
                (overall_result, unit_id)
            )
            
            # Update blood unit status based on test results
            BloodUnitModel.update_status(unit_id, new_status)
            
            flash(f'Test results saved. Overall: {overall_result}. Unit status: {new_status}.', 'success')
            return redirect(url_for('blood_unit.view', unit_id=unit_id))
            
        except Exception as e:
            flash(f'Error saving test results: {str(e)}', 'danger')
    
    return render_template('blood_unit/test_results.html', 
                          unit=unit, 
                          test_report=test_report)


@blood_unit_bp.route('/expiring')
@login_required
def expiring():
    """Show expiring blood units"""
    days = request.args.get('days', 7, type=int)
    expiring_units = BloodUnitModel.get_expiring_units(days)
    return render_template('blood_unit/expiring.html', 
                          expiring_units=expiring_units,
                          days=days)


@blood_unit_bp.route('/expired')
@login_required
def expired():
    """Show expired blood units"""
    expired_units = BloodUnitModel.get_expired_units()
    return render_template('blood_unit/expired.html', expired_units=expired_units)


@blood_unit_bp.route('/mark-expired', methods=['POST'])
@staff_required
def mark_expired():
    """Mark all expired units (manual trigger)"""
    try:
        count = BloodUnitModel.mark_expired()
        flash(f'{count} blood units marked as expired.', 'info')
    except Exception as e:
        flash(f'Error: {str(e)}', 'danger')
    
    return redirect(url_for('blood_unit.expired'))


@blood_unit_bp.route('/api/availability')
def api_availability():
    """API endpoint for blood availability"""
    availability = BloodUnitModel.get_blood_availability()
    return jsonify(availability)


@blood_unit_bp.route('/api/search')
@login_required
def api_search():
    """API endpoint for searching blood units"""
    blood_group_id = request.args.get('blood_group_id', type=int)
    units = BloodUnitModel.get_available_by_blood_group(blood_group_id)
    return jsonify(units)
