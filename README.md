# Hospital Management System (HMS)

A comprehensive web-based Hospital Management System built with Flask, SQLite, and Bootstrap, enabling efficient management of patients, doctors, appointments, and medical treatments.

## Features

### Admin Functionalities
- **Dashboard**: View statistics (doctors, patients, appointments)
- **Doctor Management**: Add, edit, and manage doctor profiles
- **Patient Management**: View and manage patient records
- **Appointment Management**: View all appointments with filtering
- **Department Management**: Create and manage medical departments
- **Search Functionality**: Search for doctors and patients
- **Deactivation**: Blacklist doctors and patients

### Doctor Functionalities
- **Dashboard**: View upcoming and today's appointments
- **Appointments**: Manage assigned appointments
- **Patient History**: View treatment records of patients
- **Treatment Recording**: Add diagnosis, prescription, and notes
- **Availability**: Set availability for next 7 days
- **Profile Management**: Update personal profile

### Patient Functionalities
- **Registration & Login**: Create account and access the system
- **Dashboard**: View upcoming appointments and departments
- **Doctor Search**: Find doctors by specialization or name
- **Appointments**: Book, reschedule, and cancel appointments
- **Medical History**: View past appointments and treatment records
- **Profile Management**: Update personal and health information

## Technology Stack

- **Backend**: Flask 3.0.0
- **Database**: SQLite with SQLAlchemy ORM
- **Frontend**: HTML5, Bootstrap 5, CSS3, JavaScript
- **Authentication**: Flask-Login
- **Form Handling**: Flask WTForms (optional)

## Requirements

- Python 3.9+
- pip (Python package manager)

## Installation & Setup

### 1. Clone or Download Project
```bash
cd "path/to/hospital-management-system"
```

### 2. Create Virtual Environment
```bash
# Windows
python -m venv .venv
.venv\Scripts\activate

# Linux/Mac
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

If you face compatibility issues with Python 3.14, update SQLAlchemy:
```bash
pip install --upgrade SQLAlchemy
```

### 4. Initialize Database
```bash
python run.py
```

The database will be created automatically on first run.

## Usage

### Starting the Application
```bash
python run.py
```

The application will be available at `http://localhost:5000`

### Default Credentials
- **Admin Login:**
  - Username: `admin`
  - Password: `admin123`

### First Time Setup
1. Login as admin
2. Create departments (specializations)
3. Add doctors with specializations
4. Patients can register and book appointments

## Project Structure

```
hospital-management-system/
├── app/
│   ├── __init__.py           # Flask app factory
│   ├── config.py             # Configuration settings
│   ├── models.py             # Database models
│   ├── routes/
│   │   ├── auth.py           # Authentication routes
│   │   ├── admin.py          # Admin routes
│   │   ├── doctor.py         # Doctor routes
│   │   ├── patient.py        # Patient routes
│   │   └── main.py           # Main routes
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css     # Custom styles
│   │   └── js/
│   │       └── main.js       # JavaScript functions
│   └── templates/
│       ├── base.html         # Base template
│       ├── index.html        # Home page
│       ├── admin/            # Admin templates
│       ├── doctor/           # Doctor templates
│       └── patient/          # Patient templates
├── run.py                    # Application entry point
├── requirements.txt          # Python dependencies
└── hospital_management.db    # SQLite database (auto-created)
```

## Database Models

### User
Base user model for admin, doctor, and patient accounts

### Doctor
Doctor profile with specialization, qualifications, and experience

### Patient
Patient profile with medical information

### Appointment
Meeting between doctor and patient with status tracking

### Treatment
Medical care record with diagnosis, prescription, and notes

### Department
Medical specialization/department

### DoctorAvailability
Doctor's available time slots for next 7 days

## Key Features Implementation

### Role-Based Access Control
- Decorators enforce role-based access to routes
- Different dashboards for each role
- Personalized views based on user role

### Appointment Management
- Prevent double-booking (same doctor, same date/time)
- Dynamic status updates (Booked → Completed → Cancelled)
- 7-day availability scheduling

### Search Functionality
- Search doctors by name or specialization
- Search patients by name, email, or phone
- Instant search suggestions via API

### Data Persistence
- SQLite database with proper relationships
- Cascading deletes for data integrity
- Indexed queries for performance

## API Endpoints

### Admin APIs
- `GET /admin/search/doctors` - Search doctors
- `GET /admin/search/patients` - Search patients

### Patient APIs
- `GET /patient/api/doctor-availability/<doctor_id>` - Get doctor availability

## Features Implemented

✅ Admin Dashboard with statistics
✅ Doctor management (add, edit, deactivate)
✅ Patient management and search
✅ Appointment booking and scheduling
✅ Treatment recording and history
✅ Doctor availability scheduling
✅ Role-based access control
✅ Search functionality
✅ Responsive Bootstrap UI
✅ Form validation (frontend & backend)
✅ Database auto-creation
✅ Session management
✅ Profile management

## Recommended Additional Features

- Email notifications for appointments
- SMS reminders
- PDF report generation
- Prescription printing
- Analytics and charts
- Payment integration
- Mobile app
- Advanced search filters
- Appointment feedback/ratings

## Security Notes

⚠️ **Important**: This is a demonstration project. Before deploying to production:
- Change the SECRET_KEY
- Enable HTTPS
- Implement proper authentication
- Add CSRF protection
- Sanitize user inputs
- Use environment variables for sensitive data
- Implement rate limiting

## Troubleshooting

### Database Issues
If the database gets corrupted, delete `hospital_management.db` and restart the app.

### Python Version Compatibility
For Python 3.14, ensure SQLAlchemy is up to date:
```bash
pip install --upgrade SQLAlchemy
```

### Port Already in Use
If port 5000 is occupied, modify `run.py`:
```python
app.run(debug=True, host='0.0.0.0', port=5001)  # Change 5000 to 5001
```

## Developer Guide

### Adding a New Route
1. Create a new file in `app/routes/`
2. Define blueprints with appropriate decorators
3. Register blueprint in `app/__init__.py`

### Adding a New Model
1. Define model in `app/models.py`
2. Initialize relationships
3. Run app to auto-create table

### Template Customization
- All templates extend `base.html`
- Bootstrap classes for styling
- Flask-Login template variables available

## License

This project is for educational purposes.

## Support

For issues or questions, please refer to the documentation or contact the development team.

## Credits

Developed as a Hospital Management System assignment using Flask and modern web technologies.
