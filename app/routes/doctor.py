from flask import Blueprint, render_template, request, redirect, url_for, flash, jsonify
from flask_login import login_required, current_user
from app.models import db, Doctor, Appointment, Patient, Treatment, DoctorAvailability, User
from datetime import datetime, timedelta, date
from functools import wraps
from sqlalchemy import or_, and_

bp = Blueprint('doctor', __name__, url_prefix='/doctor')


def doctor_required(f):
    """Decorator to check if user is doctor"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'doctor':
            flash('Access denied. Doctor privileges required.', 'danger')
            return redirect(url_for('auth.login'))
        return f(*args, **kwargs)
    return decorated_function


@bp.route('/dashboard')
@login_required
@doctor_required
def dashboard():
    """Doctor Dashboard"""
    doctor = Doctor.query.filter_by(user_id=current_user.id).first_or_404()
    
    today = date.today()
    
    # Upcoming appointments
    upcoming_appointments = Appointment.query.filter(
        Appointment.doctor_id == doctor.id,
        Appointment.appointment_date >= today,
        Appointment.status == 'Booked'
    ).order_by(Appointment.appointment_date, Appointment.appointment_time).all()
    
    # Today's appointments
    today_appointments = Appointment.query.filter(
        Appointment.doctor_id == doctor.id,
        Appointment.appointment_date == today
    ).order_by(Appointment.appointment_time).all()
    
    # Patients assigned
    patient_ids = db.session.query(Appointment.patient_id).filter(
        Appointment.doctor_id == doctor.id
    ).distinct().all()
    
    total_patients = len(patient_ids)
    
    # Completed appointments (this month)
    month_start = today.replace(day=1)
    completed_this_month = Appointment.query.filter(
        Appointment.doctor_id == doctor.id,
        Appointment.status == 'Completed',
        Appointment.appointment_date >= month_start,
        Appointment.appointment_date <= today
    ).count()
    
    return render_template('doctor/dashboard.html',
                           doctor=doctor,
                           upcoming_appointments=upcoming_appointments,
                           today_appointments=today_appointments,
                           total_patients=total_patients,
                           completed_this_month=completed_this_month)


@bp.route('/appointments')
@login_required
@doctor_required
def appointments():
    """View All Appointments"""
    doctor = Doctor.query.filter_by(user_id=current_user.id).first_or_404()
    page = request.args.get('page', 1, type=int)
    status_filter = request.args.get('status', '').strip()
    
    query = Appointment.query.filter_by(doctor_id=doctor.id).order_by(
        Appointment.appointment_date.desc()
    )
    
    if status_filter:
        query = query.filter_by(status=status_filter)
    
    appointments = query.paginate(page=page, per_page=10)
    return render_template('doctor/appointments.html', appointments=appointments, status_filter=status_filter)


@bp.route('/appointment/<int:appointment_id>/details', methods=['GET'])
@login_required
@doctor_required
def appointment_details(appointment_id):
    """View Appointment Details"""
    doctor = Doctor.query.filter_by(user_id=current_user.id).first_or_404()
    appointment = Appointment.query.get_or_404(appointment_id)
    
    if appointment.doctor_id != doctor.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('doctor.dashboard'))
    
    treatment = Treatment.query.filter_by(appointment_id=appointment_id).first()
    
    return render_template('doctor/appointment_details.html', 
                           appointment=appointment, 
                           treatment=treatment)


@bp.route('/appointment/<int:appointment_id>/complete', methods=['GET', 'POST'])
@login_required
@doctor_required
def complete_appointment(appointment_id):
    """Mark Appointment as Completed and Add Treatment"""
    doctor = Doctor.query.filter_by(user_id=current_user.id).first_or_404()
    appointment = Appointment.query.get_or_404(appointment_id)
    
    if appointment.doctor_id != doctor.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('doctor.dashboard'))
    
    if request.method == 'POST':
        diagnosis = request.form.get('diagnosis', '').strip()
        prescription = request.form.get('prescription', '').strip()
        treatment_notes = request.form.get('treatment_notes', '').strip()
        follow_up_required = request.form.get('follow_up_required') == 'on'
        follow_up_date_str = request.form.get('follow_up_date', '')
        follow_up_date = None
        if follow_up_date_str:
            try:
                follow_up_date = datetime.strptime(follow_up_date_str, '%Y-%m-%d').date()
            except ValueError:
                flash('Invalid follow-up date format. Please use YYYY-MM-DD.', 'danger')
                return redirect(url_for('doctor.complete_appointment', appointment_id=appointment_id))
        
        if not diagnosis:
            flash('Diagnosis is required.', 'danger')
            return redirect(url_for('doctor.complete_appointment', appointment_id=appointment_id))
        
        # Update appointment status
        appointment.status = 'Completed'
        appointment.updated_at = datetime.utcnow()
        
        # Create or update treatment record
        treatment = Treatment.query.filter_by(appointment_id=appointment_id).first()
        if not treatment:
            treatment = Treatment(
                appointment_id=appointment_id,
                doctor_id=doctor.id,
                patient_id=appointment.patient_id,
                diagnosis=diagnosis,
                prescription=prescription,
                treatment_notes=treatment_notes,
                follow_up_required=follow_up_required,
                follow_up_date=follow_up_date
            )
            db.session.add(treatment)
        else:
            treatment.diagnosis = diagnosis
            treatment.prescription = prescription
            treatment.treatment_notes = treatment_notes
            treatment.follow_up_required = follow_up_required
            treatment.follow_up_date = follow_up_date
        
        db.session.commit()
        flash('Appointment completed and treatment recorded.', 'success')
        return redirect(url_for('doctor.appointments'))
    
    treatment = Treatment.query.filter_by(appointment_id=appointment_id).first()
    return render_template('doctor/complete_appointment.html', 
                           appointment=appointment, 
                           treatment=treatment)


@bp.route('/appointment/<int:appointment_id>/cancel', methods=['POST'])
@login_required
@doctor_required
def cancel_appointment(appointment_id):
    """Cancel Appointment"""
    doctor = Doctor.query.filter_by(user_id=current_user.id).first_or_404()
    appointment = Appointment.query.get_or_404(appointment_id)
    
    if appointment.doctor_id != doctor.id:
        flash('Access denied.', 'danger')
        return redirect(url_for('doctor.dashboard'))
    
    appointment.status = 'Cancelled'
    appointment.updated_at = datetime.utcnow()
    db.session.commit()
    
    flash('Appointment cancelled.', 'success')
    return redirect(url_for('doctor.appointments'))


@bp.route('/patients')
@login_required
@doctor_required
def patients():
    """View All Assigned Patients"""
    doctor = Doctor.query.filter_by(user_id=current_user.id).first_or_404()
    page = request.args.get('page', 1, type=int)
    
    # Get unique patients assigned to this doctor using a JOIN (simpler and safer)
    patients = Patient.query.join(Appointment, Appointment.patient_id == Patient.id).filter(
        Appointment.doctor_id == doctor.id
    ).distinct().paginate(page=page, per_page=10)
    
    return render_template('doctor/patients.html', patients=patients)


@bp.route('/patient/<int:patient_id>/history', methods=['GET'])
@login_required
@doctor_required
def patient_history(patient_id):
    """View Patient Treatment History"""
    doctor = Doctor.query.filter_by(user_id=current_user.id).first_or_404()
    patient = Patient.query.get_or_404(patient_id)
    
    # Check if doctor has treated this patient
    appointment = Appointment.query.filter(
        Appointment.doctor_id == doctor.id,
        Appointment.patient_id == patient_id
    ).first()
    
    if not appointment:
        flash('Access denied.', 'danger')
        return redirect(url_for('doctor.patients'))
    
    # Get all appointments with treatments
    treatments = Treatment.query.filter_by(
        patient_id=patient_id,
        doctor_id=doctor.id
    ).order_by(Treatment.created_at.desc()).all()
    
    return render_template('doctor/patient_history.html', 
                           patient=patient, 
                           treatments=treatments)


@bp.route('/availability', methods=['GET', 'POST'])
@login_required
@doctor_required
def availability():
    """Set Availability for Next 7 Days"""
    doctor = Doctor.query.filter_by(user_id=current_user.id).first_or_404()
    
    if request.method == 'POST':
        # Delete existing availability for next 7 days
        today = date.today()
        end_date = today + timedelta(days=7)
        
        DoctorAvailability.query.filter(
            DoctorAvailability.doctor_id == doctor.id,
            DoctorAvailability.date >= today,
            DoctorAvailability.date <= end_date
        ).delete()
        
        # Add new availability
        for i in range(7):
            current_date = today + timedelta(days=i)
            start_time = request.form.get(f'start_time_{i}', '09:00')
            end_time = request.form.get(f'end_time_{i}', '17:00')
            is_available = request.form.get(f'available_{i}') == 'on'
            
            if is_available:
                availability = DoctorAvailability(
                    doctor_id=doctor.id,
                    date=current_date,
                    start_time=start_time,
                    end_time=end_time,
                    is_available=True
                )
                db.session.add(availability)
        
        db.session.commit()
        flash('Availability updated successfully.', 'success')
        return redirect(url_for('doctor.dashboard'))
    
    today = date.today()
    availabilities = {}
    
    for i in range(7):
        current_date = today + timedelta(days=i)
        avail = DoctorAvailability.query.filter(
            DoctorAvailability.doctor_id == doctor.id,
            DoctorAvailability.date == current_date
        ).first()
        
        if avail:
            availabilities[i] = {
                'date': current_date,
                'start_time': avail.start_time,
                'end_time': avail.end_time,
                'is_available': avail.is_available
            }
        else:
            availabilities[i] = {
                'date': current_date,
                'start_time': '09:00',
                'end_time': '17:00',
                'is_available': False
            }
    
    return render_template('doctor/availability.html', availabilities=availabilities)


@bp.route('/profile', methods=['GET', 'POST'])
@login_required
@doctor_required
def profile():
    """View/Edit Doctor Profile"""
    doctor = Doctor.query.filter_by(user_id=current_user.id).first_or_404()
    
    if request.method == 'POST':
        current_user.email = request.form.get('email', '').strip()
        doctor.phone = request.form.get('phone', '').strip()
        doctor.qualification = request.form.get('qualification', '').strip()
        
        db.session.commit()
        flash('Profile updated successfully.', 'success')
        return redirect(url_for('doctor.profile'))
    
    return render_template('doctor/profile.html', doctor=doctor)
