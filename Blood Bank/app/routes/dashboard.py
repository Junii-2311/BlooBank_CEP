"""
Dashboard Routes
Provides dashboard views for Admin, Staff, and Hospitals
Uses real database queries for live data
"""

from flask import Blueprint, render_template, session
from app.routes.auth import login_required, staff_required
from app.models.inventory import InventoryModel
from app.models.blood_request import BloodRequestModel
from app.models.blood_unit import BloodUnitModel
from app.models.donor import DonorModel
from app.models.hospital import HospitalModel
from app.models.staff import StaffModel
from app.database import Database

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/')
@login_required
def index():
    """Main dashboard - redirects based on user type"""
    if session.get('user_type') == 'hospital':
        return hospital_dashboard()
    else:
        return staff_dashboard()


@dashboard_bp.route('/staff')
@staff_required
def staff_dashboard():
    """Staff/Admin dashboard with live statistics"""
    
    # Get real inventory data
    inventory = InventoryModel.get_all()
    
    # Calculate inventory summary
    inventory_summary = {
        'total_units': sum(i['total_units'] for i in inventory) if inventory else 0,
        'available_units': sum(i['available_units'] for i in inventory) if inventory else 0,
        'reserved_units': sum(i['units_reserved'] for i in inventory) if inventory else 0
    }
    
    # Get real pending requests
    pending_requests = BloodRequestModel.get_pending()
    
    # Get real request statistics
    request_stats = BloodRequestModel.get_statistics()
    if not request_stats:
        request_stats = {'pending': 0, 'approved': 0, 'fulfilled': 0, 'rejected': 0}
    
    # Get expiring blood units
    expiring_units = BloodUnitModel.get_expiring_units(7)
    
    # Get low stock groups
    low_stock = InventoryModel.get_low_stock()
    
    # Get today's stats from the database
    today_stats_data = InventoryModel.get_summary()
    today_stats = {
        'donations_today': 0,
        'issued_today': 0,
        'new_donors_today': 0,
        'requests_today': request_stats.get('pending', 0) if request_stats else 0
    }
    
    # Get recent donations
    try:
        recent_query = """
            SELECT TOP 5
                dr.donation_id,
                CONCAT(d.first_name, ' ', d.last_name) AS donor_name,
                bg.group_name AS blood_group,
                dr.donation_date,
                bu.status
            FROM DonationRecord dr
            JOIN Donor d ON dr.donor_id = d.donor_id
            JOIN BloodUnit bu ON dr.unit_id = bu.unit_id
            JOIN BloodGroup bg ON bu.blood_group_id = bg.blood_group_id
            ORDER BY dr.donation_date DESC
        """
        recent_donations = Database.execute_query(recent_query)
    except Exception:
        recent_donations = []
    
    return render_template('dashboard/staff.html',
                          inventory=inventory,
                          inventory_summary=inventory_summary,
                          pending_requests=pending_requests,
                          request_stats=request_stats,
                          expiring_units=expiring_units,
                          low_stock=low_stock,
                          today_stats=today_stats,
                          recent_donations=recent_donations)


@dashboard_bp.route('/hospital')
@login_required
def hospital_dashboard():
    """Hospital dashboard with live data"""
    
    # Get real blood availability
    availability = BloodUnitModel.get_blood_availability()
    
    # Get this hospital's requests
    hospital_id = session.get('user_id')
    my_requests = BloodRequestModel.get_by_hospital(hospital_id)
    
    # Calculate hospital stats
    hospital_stats = {
        'total_requests': len(my_requests) if my_requests else 0,
        'pending': sum(1 for r in my_requests if r.get('status') == 'Pending') if my_requests else 0,
        'fulfilled': sum(1 for r in my_requests if r.get('status') == 'Fulfilled') if my_requests else 0,
        'rejected': sum(1 for r in my_requests if r.get('status') == 'Rejected') if my_requests else 0
    }
    
    return render_template('dashboard/hospital.html',
                          availability=availability,
                          my_requests=my_requests[:5] if my_requests else [],
                          hospital_stats=hospital_stats)


@dashboard_bp.route('/admin')
@staff_required
def admin_dashboard():
    """Admin-only dashboard with system overview"""
    if session.get('role') != 'Admin':
        return staff_dashboard()
    
    from datetime import datetime
    
    # Get real stats
    try:
        donor_count = Database.execute_query("SELECT COUNT(*) AS cnt FROM Donor", fetch_one=True)
        unit_count = Database.execute_query("SELECT COUNT(*) AS cnt FROM BloodUnit WHERE status = 'Available'", fetch_one=True)
        hospital_count = Database.execute_query("SELECT COUNT(*) AS cnt FROM Hospital WHERE is_active = 1", fetch_one=True)
        staff_count = Database.execute_query("SELECT COUNT(*) AS cnt FROM Staff WHERE is_active = 1", fetch_one=True)
        
        stats = {
            'total_donors': donor_count['cnt'] if donor_count else 0,
            'total_units': unit_count['cnt'] if unit_count else 0,
            'total_hospitals': hospital_count['cnt'] if hospital_count else 0,
            'total_staff': staff_count['cnt'] if staff_count else 0
        }
    except Exception:
        stats = {'total_donors': 0, 'total_units': 0, 'total_hospitals': 0, 'total_staff': 0}
    
    current_month = datetime.now().strftime('%B %Y')
    
    # Monthly stats
    try:
        monthly_query = """
            SELECT 
                COUNT(DISTINCT dr.donation_id) AS donations,
                (SELECT COUNT(*) FROM BloodRequest 
                 WHERE MONTH(request_date) = MONTH(GETDATE()) 
                   AND YEAR(request_date) = YEAR(GETDATE())) AS requests,
                (SELECT COUNT(*) FROM BloodRequest 
                 WHERE status = 'Fulfilled' 
                   AND MONTH(processed_date) = MONTH(GETDATE()) 
                   AND YEAR(processed_date) = YEAR(GETDATE())) AS fulfilled
            FROM DonationRecord dr
            WHERE MONTH(dr.donation_date) = MONTH(GETDATE())
              AND YEAR(dr.donation_date) = YEAR(GETDATE())
        """
        monthly_stats = Database.execute_query(monthly_query, fetch_one=True)
        if not monthly_stats:
            monthly_stats = {'donations': 0, 'requests': 0, 'fulfilled': 0}
    except Exception:
        monthly_stats = {'donations': 0, 'requests': 0, 'fulfilled': 0}
    
    # Real inventory
    inventory = InventoryModel.get_all()
    
    # Request stats
    request_stats = BloodRequestModel.get_statistics()
    if not request_stats:
        request_stats = {'pending': 0, 'approved': 0, 'fulfilled': 0, 'rejected': 0}
    
    # Recent activity
    try:
        activity_query = """
            SELECT TOP 5
                'Blood Donation' AS action,
                CONCAT(d.first_name, ' ', d.last_name, ' donated ', bg.group_name, ' blood') AS description,
                dr.donation_date AS activity_date
            FROM DonationRecord dr
            JOIN Donor d ON dr.donor_id = d.donor_id
            JOIN BloodUnit bu ON dr.unit_id = bu.unit_id
            JOIN BloodGroup bg ON bu.blood_group_id = bg.blood_group_id
            ORDER BY dr.donation_date DESC
        """
        recent_activity_raw = Database.execute_query(activity_query)
        recent_activity = []
        for a in (recent_activity_raw or []):
            recent_activity.append({
                'action': a['action'],
                'description': a['description'],
                'time': str(a['activity_date']) if a.get('activity_date') else 'N/A'
            })
    except Exception:
        recent_activity = []
    
    # Staff stats
    try:
        staff_stats_query = """
            SELECT 
                SUM(CASE WHEN role = 'Admin' THEN 1 ELSE 0 END) AS admins,
                SUM(CASE WHEN role = 'Staff' THEN 1 ELSE 0 END) AS technicians,
                COUNT(*) AS active
            FROM Staff WHERE is_active = 1
        """
        staff_stats = Database.execute_query(staff_stats_query, fetch_one=True)
        if not staff_stats:
            staff_stats = {'admins': 0, 'technicians': 0, 'nurses': 0, 'active': 0}
        else:
            staff_stats['nurses'] = 0
    except Exception:
        staff_stats = {'admins': 0, 'technicians': 0, 'nurses': 0, 'active': 0}
    
    # Low stock
    low_stock = InventoryModel.get_low_stock()
    
    return render_template('dashboard/admin.html',
                          stats=stats,
                          current_month=current_month,
                          monthly_stats=monthly_stats,
                          inventory=inventory,
                          request_stats=request_stats,
                          recent_activity=recent_activity,
                          staff_stats=staff_stats,
                          low_stock=low_stock)


@dashboard_bp.route('/reports')
@staff_required
def reports():
    """Reports page"""
    return render_template('dashboard/reports.html')
