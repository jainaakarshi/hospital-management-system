from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from app.models import db, Patient, Doctor, Appointment, Treatment, Department, DoctorAvailability, User
from datetime import datetime, timedelta, date
from functools import wraps
from sqlalchemy import or_, and_

bp = Blueprint('patient', __name__, url_prefix='/patient')


def patient_required(f):
    """Decorator to check if user is patient"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'patient':
            flash('Access denied. Patient privileges required.', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function


@bp.route('/dashboard')
@login_required
@patient_required
def dashboard():
    """Patient Dashboard"""
    patient = Patient.query.filter_by(user_id=current_user.id).first_or_404()
    
    today = date.today()
    
    # Upcoming appointments
    upcoming_appointments = Appointment.query.filter(
        Appointment.patient_id == patient.id,
        Appointment.appointment_date >= today,
        Appointment.status == 'Booked'
    ).order_by(Appointment.appointment_date, Appointment.appointment_time).limit(5).all()
    
    # All departments
    departments = Department.query.all()
    
    # Available doctors for next 7 days
    end_date = today + timedelta(days=7)
    available_doctors = db.session.query(Doctor).join(DoctorAvailability).filter(
        DoctorAvailability.date >= today,
        DoctorAvailability.date <= end_date,
        DoctorAvailability.is_available == True,
        Doctor.is_active == True
    ).distinct().all()
    
    return render_template('patient/dashboard.html',
                           patient=patient,
                           upcoming_appointments=upcoming_appointments,
                           departments=departments,
                           available_doctors=available_doctors)


@bp.route('/search-doctors', methods=['GET'])
@login_required
@patient_required
def search_doctors():
    """Search Doctors by Specialization or Name"""
    search_type = request.args.get('type', 'specialization')  # 'specialization' or 'name'
    search_query = request.args.get('q', '').strip()
    
    today = date.today()
    end_date = today + timedelta(days=7)
    
    if search_type == 'specialization':
        departments = Department.query.filter(
            Department.name.ilike(f'%{search_query}%')
        ).all()
        
        doctors = db.session.query(Doctor).join(Department).join(DoctorAvailability).filter(
            Department.id.in_([d.id for d in departments]),
            DoctorAvailability.date >= today,
            DoctorAvailability.date <= end_date,
            DoctorAvailability.is_available == True,
            Doctor.is_active == True
        ).distinct().all()
    else:
        doctors = db.session.query(Doctor).join(User).join(DoctorAvailability).filter(
            User.username.ilike(f'%{search_query}%'),
            DoctorAvailability.date >= today,
            DoctorAvailability.date <= end_date,
            DoctorAvailability.is_available == True,
            Doctor.is_active == True
        ).distinct().all()
    
    return render_template('patient/search_doctors.html', 
                           doctors=doctors, 
                           search_type=search_type,
                           search_query=search_query)


@bp.route('/doctor/<int:doctor_id>/profile', methods=['GET'])
@login_required
@patient_required
def doctor_profile(doctor_id):
    """View Doctor Profile and Availability"""
    doctor = Doctor.query.get_or_404(doctor_id)
    
    if not doctor.is_active:
        flash('Doctor is not available.', 'danger')
        return redirect(url_for('patient.dashboard'))
    
    today = date.today()
    end_date = today + timedelta(days=7)
    
    # Get availability
    availabilities = DoctorAvailability.query.filter(
        DoctorAvailability.doctor_id == doctor_id,
        DoctorAvailability.date >= today,
        DoctorAvailability.date <= end_date,
        DoctorAvailability.is_available == True
    ).order_by(DoctorAvailability.date).all()
    
    return render_template('patient/doctor_profile.html', 
                           doctor=doctor, 
                           availabilities=availabilities)


@bp.route('/appointment/book/<int:doctor_id>', methods=['GET', 'POST'])
@login_required
@patient_required
def book_appointment(doctor_id):
    """Book Appointment with Doctor"""
    patient = Patient.query.filter_by(user_id=current_user.id).first_or_404()
    doctor = Doctor.query.get_or_404(doctor_id)
    
    if not doctor.is_active:
        flash('Doctor is not available.', 'danger')
        return redirect(url_for('patient.dashboard'))
    
    if request.method == 'POST':
        appointment_date_str = request.form.get('appointment_date', '').strip()
        appointment_time = request.form.get('appointment_time', '').strip()
        reason = request.form.get('reason', '').strip()
        
        # Validate input
        errors = []
        if not appointment_date_str:
            errors.append('Appointment date is required.')
        if not appointment_time:
            errors.append('Appointment time is required.')
        
        if errors:
            for error in errors:
                flash(error, 'danger')
            return redirect(url_for('patient.book_appointment', doctor_id=doctor_id))
        
        try:
            appointment_date = datetime.strptime(appointment_date_str, '%Y-%m-%d').date()
        except:
            flash('Invalid appointment date.', 'danger')
            return redirect(url_for('patient.book_appointment', doctor_id=doctor_id))
        
        # Check if date is in future
        if appointment_date < date.today():
            flash('Appointment date must be in the future.', 'danger')
            return redirect(url_for('patient.book_appointment', doctor_id=doctor_id))
        
        # Check if doctor has availability on that date
        availability = DoctorAvailability.query.filter(
            DoctorAvailability.doctor_id == doctor_id,
            DoctorAvailability.date == appointment_date,
            DoctorAvailability.is_available == True
        ).first()
        
        if not availability:
            flash('Doctor is not available on selected date.', 'danger')
            return redirect(url_for('patient.book_appointment', doctor_id=doctor_id))
        
        # Check if doctor already has appointment at this time
        existing_appointment = Appointment.query.filter(
            Appointment.doctor_id == doctor_id,
            Appointment.appointment_date == appointment_date,
            Appointment.appointment_time == appointment_time,
            Appointment.status != 'Cancelled'
        ).first()
        
        if existing_appointment:
            flash('Doctor already has an appointment at this time.', 'danger')
            return redirect(url_for('patient.book_appointment', doctor_id=doctor_id))
        
        # Check if patient already has appointment with same doctor on same date
        patient_appointment = Appointment.query.filter(
            Appointment.patient_id == patient.id,
            Appointment.doctor_id == doctor_id,
            Appointment.appointment_date == appointment_date,
            Appointment.status != 'Cancelled'
        ).first()
        
        if patient_appointment:
            flash('You already have an appointment with this doctor on this date.', 'danger')
            return redirect(url_for('patient.book_appointment', doctor_id=doctor_id))
        
        # Create appointment
        appointment = Appointment(
            patient_id=patient.id,
            doctor_id=doctor_id,
            appointment_date=appointment_date,
            appointment_time=appointment_time,
            reason=reason,
            status='Booked'
        )
        db.session.add(appointment)
        db.session.commit()
        
        flash('Appointment booked successfully!', 'success')
        return redirect(url_for('patient.appointments'))
    
    today = date.today()
    end_date = today + timedelta(days=7)
    
    availabilities = DoctorAvailability.query.filter(
        DoctorAvailability.doctor_id == doctor_id,
        DoctorAvailability.date >= today,
        DoctorAvailability.date <= end_date,
        DoctorAvailability.is_available == True
    ).order_by(DoctorAvailability.date).all()
    
    return render_template('patient/book_appointment.html', 
                           doctor=doctor, 
                           availabilities=availabilities)


@bp.route('/appointments')
@login_required
@patient_required
def appointments():
    """View Patient's Appointments"""
    patient = Patient.query.filter_by(user_id=current_user.id).first_or_404()
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', '').strip()
    
    query = Appointment.query.filter_by(patient_id=patient.id).order_by(
        Appointment.appointment_date.desc()
    )
    
    if status_filter:
        query = query.filter_by(status=status_filter)
    
    appointments = query.paginate(page=page, per_page=10)
    return render_template('patient/appointments.html', 
                           appointments=appointments, 
                           status_filter=status_filter)


@bp.route('/appointment/<int:appointment_id>/view', methods=['GET'])
@login_required
@patient_required
def view_appointment(appointment_id):
    """View Appointment Details and Treatment"""
    patient = Patient.query.filter_by(user_id=current_user.id).first_or_404()
    appointment = Appointment.query.get_or_404(appointment_id)
    
    if appointment.patient_id != patient.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('patient.appointments'))
    
    treatment = Treatment.query.filter_by(appointment_id=appointment_id).first()
    
    return render_template('patient/view_appointment.html', 
                           appointment=appointment, 
                           treatment=treatment)


@bp.route('/appointment/<int:appointment_id>/cancel', methods=['POST'])
@login_required
@patient_required
def cancel_appointment(appointment_id):
    """Cancel Appointment"""
    patient = Patient.query.filter_by(user_id=current_user.id).first_or_404()
    appointment = Appointment.query.get_or_404(appointment_id)
    
    if appointment.patient_id != patient.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('patient.appointments'))
    
    if appointment.status == 'Completed':
        flash('Cannot cancel a completed appointment.', 'danger')
        return redirect(url_for('patient.appointments'))
    
    appointment.status = 'Cancelled'
    appointment.updated_at = datetime.utcnow()
    db.session.commit()
    
    flash('Appointment cancelled successfully.', 'success')
    return redirect(url_for('patient.appointments'))


@bp.route('/appointment/<int:appointment_id>/reschedule', methods=['GET', 'POST'])
@login_required
@patient_required
def reschedule_appointment(appointment_id):
    """Reschedule Appointment"""
    patient = Patient.query.filter_by(user_id=current_user.id).first_or_404()
    appointment = Appointment.query.get_or_404(appointment_id)
    
    if appointment.patient_id != patient.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('patient.appointments'))
    
    if appointment.status != 'Booked':
        flash('Can only reschedule booked appointments.', 'danger')
        return redirect(url_for('patient.appointments'))
    
    doctor = appointment.doctor
    
    if request.method == 'POST':
        new_date_str = request.form.get('appointment_date', '').strip()
        new_time = request.form.get('appointment_time', '').strip()
        
        if not new_date_str or not new_time:
            flash('Date and time are required.', 'danger')
            return redirect(url_for('patient.reschedule_appointment', appointment_id=appointment_id))
        
        try:
            new_date = datetime.strptime(new_date_str, '%Y-%m-%d').date()
        except:
            flash('Invalid appointment date.', 'danger')
            return redirect(url_for('patient.reschedule_appointment', appointment_id=appointment_id))
        
        # Same validation as booking
        if new_date < date.today():
            flash('Appointment date must be in the future.', 'danger')
            return redirect(url_for('patient.reschedule_appointment', appointment_id=appointment_id))
        
        existing = Appointment.query.filter(
            Appointment.doctor_id == doctor.id,
            Appointment.appointment_date == new_date,
            Appointment.appointment_time == new_time,
            Appointment.id != appointment_id,
            Appointment.status != 'Cancelled'
        ).first()
        
        if existing:
            flash('Doctor already has an appointment at this time.', 'danger')
            return redirect(url_for('patient.reschedule_appointment', appointment_id=appointment_id))
        
        # Update appointment
        appointment.appointment_date = new_date
        appointment.appointment_time = new_time
        appointment.updated_at = datetime.utcnow()
        db.session.commit()
        
        flash('Appointment rescheduled successfully.', 'success')
        return redirect(url_for('patient.appointments'))
    
    today = date.today()
    end_date = today + timedelta(days=7)
    
    availabilities = DoctorAvailability.query.filter(
        DoctorAvailability.doctor_id == doctor.id,
        DoctorAvailability.date >= today,
        DoctorAvailability.date <= end_date,
        DoctorAvailability.is_available == True
    ).order_by(DoctorAvailability.date).all()
    
    return render_template('patient/reschedule_appointment.html', 
                           appointment=appointment, 
                           doctor=doctor,
                           availabilities=availabilities)


@bp.route('/treatment-history')
@login_required
@patient_required
def treatment_history():
    """View Treatment History"""
    patient = Patient.query.filter_by(user_id=current_user.id).first_or_404()
    page = request.args.get('page', 1, type=int)
    
    treatments = Treatment.query.filter_by(patient_id=patient.id).order_by(
        Treatment.created_at.desc()
    ).paginate(page=page, per_page=10)
    
    return render_template('patient/treatment_history.html', treatments=treatments)


@bp.route('/profile', methods=['GET', 'POST'])
@login_required
@patient_required
def profile():
    """View/Edit Patient Profile"""
    patient = Patient.query.filter_by(user_id=current_user.id).first_or_404()
    
    if request.method == 'POST':
        current_user.email = request.form.get('email', '').strip()
        patient.phone = request.form.get('phone', '').strip()
        patient.address = request.form.get('address', '').strip()
        patient.gender = request.form.get('gender', '').strip()
        patient.blood_group = request.form.get('blood_group', '').strip()
        patient.emergency_contact = request.form.get('emergency_contact', '').strip()
        
        db.session.commit()
        flash('Profile updated successfully.', 'success')
        return redirect(url_for('patient.profile'))
    
    return render_template('patient/profile.html', patient=patient)


@bp.route('/api/doctor-availability/<int:doctor_id>', methods=['GET'])
@login_required
@patient_required
def get_doctor_availability(doctor_id):
    """Get doctor availability for booking form"""
    doctor = Doctor.query.get_or_404(doctor_id)
    
    today = date.today()
    end_date = today + timedelta(days=7)
    
    availabilities = DoctorAvailability.query.filter(
        DoctorAvailability.doctor_id == doctor_id,
        DoctorAvailability.date >= today,
        DoctorAvailability.date <= end_date,
        DoctorAvailability.is_available == True
    ).order_by(DoctorAvailability.date).all()
    
    result = [
        {
            'date': a.date.strftime('%Y-%m-%d'),
            'day': a.date.strftime('%A'),
            'start_time': a.start_time,
            'end_time': a.end_time
        }
        for a in availabilities
    ]
    
    return jsonify(result)
