from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from app.models import db, User, Doctor, Patient, Appointment, Department, DoctorAvailability, Treatment
from datetime import datetime, timedelta
from functools import wraps
from sqlalchemy import or_, and_

bp = Blueprint('admin', __name__, url_prefix='/admin')


def admin_required(f):
    """Decorator to check if user is admin"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('Access denied. Admin privileges required.', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function


@bp.route('/dashboard')
@login_required
@admin_required
def dashboard():
    """Admin Dashboard"""
    total_doctors = Doctor.query.count()
    total_patients = Patient.query.count()
    total_appointments = Appointment.query.count()
    
    # Upcoming appointments
    today = datetime.now().date()
    upcoming_appointments = Appointment.query.filter(
        Appointment.appointment_date >= today,
        Appointment.status == 'Booked'
    ).count()
    
    # Recent appointments
    recent_appointments = Appointment.query.order_by(
        Appointment.created_at.desc()
    ).limit(5).all()
    
    return render_template('admin/dashboard.html',
                           total_doctors=total_doctors,
                           total_patients=total_patients,
                           total_appointments=total_appointments,
                           upcoming_appointments=upcoming_appointments,
                           recent_appointments=recent_appointments)


@bp.route('/departments')
@login_required
@admin_required
def departments():
    """View All Departments"""
    departments = Department.query.all()
    return render_template('admin/departments.html', departments=departments)


@bp.route('/department/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_department():
    """Add New Department"""
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        description = request.form.get('description', '').strip()
        
        if not name:
            flash('Department name is required.', 'danger')
            return redirect(url_for('admin.add_department'))
        
        if Department.query.filter_by(name=name).first():
            flash('Department already exists.', 'danger')
            return redirect(url_for('admin.add_department'))
        
        department = Department(name=name, description=description)
        db.session.add(department)
        db.session.commit()
        
        flash('Department added successfully.', 'success')
        return redirect(url_for('admin.departments'))
    
    return render_template('admin/add_department.html')


@bp.route('/doctors')
@login_required
@admin_required
def doctors():
    """View All Doctors"""
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '').strip()
    
    query = Doctor.query.join(User).join(Department)
    
    if search:
        query = query.filter(
            or_(
                User.username.ilike(f'%{search}%'),
                User.email.ilike(f'%{search}%'),
                Department.name.ilike(f'%{search}%')
            )
        )
    
    doctors = query.paginate(page=page, per_page=10)
    return render_template('admin/doctors.html', doctors=doctors, search=search)


@bp.route('/doctor/add', methods=['GET', 'POST'])
@login_required
@admin_required
def add_doctor():
    """Add New Doctor"""
    departments = Department.query.all()
    
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '').strip()
        phone = request.form.get('phone', '').strip()
        qualification = request.form.get('qualification', '').strip()
        experience_years = request.form.get('experience_years', type=int)
        department_id = request.form.get('department_id', type=int)
        
        # Validation
        errors = []
        if not username or len(username) < 3:
            errors.append('Username must be at least 3 characters.')
        if not email or '@' not in email:
            errors.append('Valid email is required.')
        if not password or len(password) < 6:
            errors.append('Password must be at least 6 characters.')
        if not department_id:
            errors.append('Department is required.')
        
        if User.query.filter_by(username=username).first():
            errors.append('Username already exists.')
        if User.query.filter_by(email=email).first():
            errors.append('Email already exists.')
        
        if errors:
            for error in errors:
                flash(error, 'danger')
            return redirect(url_for('admin.add_doctor'))
        
        # Create user
        user = User(
            username=username,
            email=email,
            role='doctor',
            is_active=True
        )
        user.set_password(password)
        
        db.session.add(user)
        db.session.commit()
        
        # Create doctor profile
        doctor = Doctor(
            user_id=user.id,
            department_id=department_id,
            phone=phone,
            qualification=qualification,
            experience_years=experience_years,
            is_active=True
        )
        db.session.add(doctor)
        db.session.commit()
        
        flash('Doctor added successfully.', 'success')
        return redirect(url_for('admin.doctors'))
    
    return render_template('admin/add_doctor.html', departments=departments)


@bp.route('/doctor/<int:doctor_id>/edit', methods=['GET', 'POST'])
@login_required
@admin_required
def edit_doctor(doctor_id):
    """Edit Doctor Profile"""
    doctor = Doctor.query.get_or_404(doctor_id)
    departments = Department.query.all()
    
    if request.method == 'POST':
        new_username = request.form.get('username', '').strip()
        
        # Validate new username if changed
        if new_username and new_username != doctor.user.username:
            if User.query.filter_by(username=new_username).first():
                flash('Username already exists.', 'danger')
                return redirect(url_for('admin.edit_doctor', doctor_id=doctor_id))
            doctor.user.username = new_username
        
        doctor.user.email = request.form.get('email', '').strip()
        doctor.phone = request.form.get('phone', '').strip()
        doctor.qualification = request.form.get('qualification', '').strip()
        doctor.experience_years = request.form.get('experience_years', type=int)
        doctor.department_id = request.form.get('department_id', type=int)
        
        db.session.commit()
        flash('Doctor updated successfully.', 'success')
        return redirect(url_for('admin.doctors'))
    
    return render_template('admin/edit_doctor.html', doctor=doctor, departments=departments)


@bp.route('/doctor/<int:doctor_id>/toggle', methods=['POST'])
@login_required
@admin_required
def toggle_doctor_status(doctor_id):
    """Activate/Deactivate Doctor"""
    doctor = Doctor.query.get_or_404(doctor_id)
    doctor.is_active = not doctor.is_active
    doctor.user.is_active = doctor.is_active
    db.session.commit()
    
    status = 'activated' if doctor.is_active else 'deactivated'
    flash(f'Doctor {status} successfully.', 'success')
    return redirect(url_for('admin.doctors'))


@bp.route('/patients')
@login_required
@admin_required
def patients():
    """View All Patients"""
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '').strip()
    
    query = Patient.query.join(User)
    
    if search:
        query = query.filter(
            or_(
                User.username.ilike(f'%{search}%'),
                User.email.ilike(f'%{search}%'),
                Patient.phone.ilike(f'%{search}%')
            )
        )
    
    patients = query.paginate(page=page, per_page=10)
    return render_template('admin/patients.html', patients=patients, search=search)


@bp.route('/patient/<int:patient_id>/view', methods=['GET'])
@login_required
@admin_required
def view_patient(patient_id):
    """View Patient Details"""
    patient = Patient.query.get_or_404(patient_id)
    appointments = Appointment.query.filter_by(patient_id=patient_id).all()
    
    return render_template('admin/view_patient.html', patient=patient, appointments=appointments)


@bp.route('/patient/<int:patient_id>/toggle', methods=['POST'])
@login_required
@admin_required
def toggle_patient_status(patient_id):
    """Activate/Deactivate Patient"""
    patient = Patient.query.get_or_404(patient_id)
    patient.is_active = not patient.is_active
    patient.user.is_active = patient.is_active
    db.session.commit()
    
    status = 'activated' if patient.is_active else 'deactivated'
    flash(f'Patient {status} successfully.', 'success')
    return redirect(url_for('admin.patients'))


@bp.route('/appointments')
@login_required
@admin_required
def appointments():
    """View All Appointments"""
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', '').strip()
    
    query = Appointment.query.order_by(Appointment.appointment_date.desc())
    
    if status_filter:
        query = query.filter_by(status=status_filter)
    
    appointments = query.paginate(page=page, per_page=10)
    return render_template('admin/appointments.html', appointments=appointments, status_filter=status_filter)


@bp.route('/appointment/<int:appointment_id>/view', methods=['GET'])
@login_required
@admin_required
def view_appointment(appointment_id):
    """View Appointment Details"""
    appointment = Appointment.query.get_or_404(appointment_id)
    treatment = Treatment.query.filter_by(appointment_id=appointment_id).first()
    
    return render_template('admin/view_appointment.html', appointment=appointment, treatment=treatment)


@bp.route('/search/doctors', methods=['GET'])
@login_required
@admin_required
def search_doctors():
    """Search Doctors API"""
    search = request.args.get('q', '').strip()
    
    if len(search) < 2:
        return jsonify([])
    
    doctors = Doctor.query.join(User).join(Department).filter(
        or_(
            User.username.ilike(f'%{search}%'),
            Department.name.ilike(f'%{search}%')
        )
    ).limit(10).all()
    
    result = [
        {
            'id': d.id,
            'name': d.user.username,
            'specialty': d.department.name,
            'email': d.user.email
        }
        for d in doctors
    ]
    
    return jsonify(result)


@bp.route('/search/patients', methods=['GET'])
@login_required
@admin_required
def search_patients():
    """Search Patients API"""
    search = request.args.get('q', '').strip()
    
    if len(search) < 2:
        return jsonify([])
    
    patients = Patient.query.join(User).filter(
        or_(
            User.username.ilike(f'%{search}%'),
            User.email.ilike(f'%{search}%'),
            Patient.phone.ilike(f'%{search}%')
        )
    ).limit(10).all()
    
    result = [
        {
            'id': p.id,
            'name': p.user.username,
            'email': p.user.email,
            'phone': p.phone
        }
        for p in patients
    ]
    
    return jsonify(result)
