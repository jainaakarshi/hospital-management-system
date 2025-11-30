# Hospital Management System (HMS) - Architecture & Features

**Version:** 1.2  
**Last Updated:** November 30, 2025  
**Technology Stack:** Flask 3.0.0, SQLite, Bootstrap 5

---

## 📋 Table of Contents
1. [Project Overview](#project-overview)
2. [Architecture](#architecture)
3. [Database Schema](#database-schema)
4. [Module Structure](#module-structure)
5. [Features by Role](#features-by-role)
6. [API Endpoints](#api-endpoints)
7. [Technology Stack](#technology-stack)

---

## 🎯 Project Overview

**Hospital Management System (HMS)** is a comprehensive web-based platform designed to streamline hospital operations and improve patient-provider interactions. The system enables:

- Patient registration, appointment booking, and medical history tracking
- Doctor profile management, availability settings, and treatment recording
- Admin oversight of all system operations with search and filtering capabilities
- Secure role-based access control
- Real-time appointment status management

### Key Statistics
- **7 Database Models** with normalized relationships
- **37 API Routes** across 5 route modules
- **20+ HTML Templates** with responsive Bootstrap UI
- **3 User Roles** with distinct permission levels

---

## 🏗️ Architecture

### Application Structure

```
mad aakarshi/
├── app/
│   ├── __init__.py              # Flask app factory & initialization
│   ├── config.py                # Configuration settings
│   ├── models.py                # SQLAlchemy ORM models (7 models)
│   ├── routes/
│   │   ├── __init__.py
│   │   ├── auth.py              # Authentication (3 routes)
│   │   ├── admin.py             # Admin operations (14 routes)
│   │   ├── doctor.py            # Doctor operations (9 routes)
│   │   ├── patient.py           # Patient operations (11 routes)
│   │   └── main.py              # Main/home routes
│   ├── static/
│   │   ├── css/
│   │   │   └── style.css        # Custom styles
│   │   └── js/
│   │       └── main.js          # JavaScript utilities
│   ├── templates/
│   │   ├── base.html            # Base template
│   │   ├── index.html           # Home page
│   │   ├── auth/                # Auth templates (login, register)
│   │   ├── admin/               # 10 admin templates
│   │   ├── doctor/              # 8 doctor templates
│   │   └── patient/             # 10 patient templates
│   └── uploads/                 # File upload directory
├── instance/                    # Instance-specific files
├── run.py                       # Application entry point
├── init_db.py                   # Database initialization
└── requirements.txt             # Python dependencies
```

### Architectural Layers

```
┌─────────────────────────────────────────────────────┐
│         Presentation Layer (HTML/Bootstrap)          │
│  • Responsive templates (20+ pages)                  │
│  • Client-side validation                           │
│  • Real-time availability display                   │
└─────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────┐
│         Application Layer (Flask Routes)             │
│  • 5 route modules (auth, admin, doctor, patient)   │
│  • Request handling & validation                    │
│  • Role-based access control                        │
│  • Session management                               │
└─────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────┐
│         Data Access Layer (SQLAlchemy ORM)           │
│  • 7 database models                                │
│  • Query optimization with indexes                  │
│  • Relationship management                          │
│  • Transaction handling                             │
└─────────────────────────────────────────────────────┘
                          ↓
┌─────────────────────────────────────────────────────┐
│         Database Layer (SQLite)                      │
│  • Persistent data storage                          │
│  • 9 database tables with foreign keys              │
│  • Indexed columns for performance                  │
└─────────────────────────────────────────────────────┘
```

---

## 💾 Database Schema

### 7 Core Models with 9 Tables

#### 1. **User** (Base Authentication Model)
- `id` (PK): Integer, Primary Key
- `username` (Unique, Indexed): String(80)
- `email` (Unique, Indexed): String(120)
- `password_hash`: String(255)
- `role` (Enum): 'admin', 'doctor', 'patient'
- `is_active`: Boolean (default: True)
- `created_at`: DateTime (auto-set)
- **Relationships**: doctor_profile, patient_profile

#### 2. **Department** (Medical Specializations)
- `id` (PK): Integer
- `name` (Unique, Indexed): String(100)
- `description`: Text (nullable)
- `created_at`: DateTime
- **Relationships**: doctors (1:N)

#### 3. **Doctor** (Doctor Profiles)
- `id` (PK): Integer
- `user_id` (FK, Unique): References User
- `department_id` (FK): References Department
- `phone`: String(20)
- `address`: Text
- `qualification`: String(200)
- `experience_years`: Integer
- `is_active`: Boolean (default: True)
- `created_at`: DateTime
- **Relationships**: user (1:1), department (M:1), appointments (1:N), treatments (1:N), availabilities (1:N)
- **Indexes**: Optimized for doctor queries

#### 4. **Patient** (Patient Profiles)
- `id` (PK): Integer
- `user_id` (FK, Unique): References User
- `phone`: String(20)
- `address`: Text
- `date_of_birth`: Date
- `gender`: String(10)
- `blood_group`: String(5)
- `emergency_contact`: String(20)
- `medical_history`: Text
- `is_active`: Boolean
- `created_at`: DateTime
- **Relationships**: user (1:1), appointments (1:N), treatments (1:N)

#### 5. **Appointment** (Doctor-Patient Appointments)
- `id` (PK): Integer
- `patient_id` (FK): References Patient
- `doctor_id` (FK): References Doctor
- `appointment_date` (Indexed): Date
- `appointment_time`: String(5) [HH:MM format]
- `reason`: Text
- `status` (Enum): 'Booked', 'Completed', 'Cancelled'
- `notes`: Text
- `created_at`, `updated_at`: DateTime
- **Relationships**: patient, doctor, treatment (1:1)
- **Composite Indexes**: (appointment_date, doctor_id), (patient_id, appointment_date)

#### 6. **Treatment** (Medical Records/Care)
- `id` (PK): Integer
- `appointment_id` (FK, Unique): References Appointment
- `doctor_id` (FK): References Doctor
- `patient_id` (FK): References Patient
- `diagnosis`: Text (required)
- `prescription`: Text (nullable)
- `treatment_notes`: Text
- `follow_up_required`: Boolean
- `follow_up_date`: Date
- `created_at`: DateTime
- **Relationships**: appointment (1:1), doctor (M:1), patient (M:1)

#### 7. **DoctorAvailability** (Doctor Schedule)
- `id` (PK): Integer
- `doctor_id` (FK): References Doctor
- `date` (Indexed): Date
- `start_time`: String(5) [HH:MM]
- `end_time`: String(5) [HH:MM]
- `is_available`: Boolean
- `created_at`: DateTime
- **Relationships**: doctor (M:1)
- **Index**: (doctor_id, date)

#### 8. **Admin** (Admin Profiles)
- `id` (PK): Integer
- `user_id` (FK, Unique): References User
- `phone`: String(20)
- `address`: Text
- `created_at`: DateTime
- **Relationships**: user (M:1)

---

## 📁 Module Structure

### 1. **Authentication Module** (`auth.py`)
**Routes:** 3  
**Access:** Public

| Route | Method | Purpose |
|-------|--------|---------|
| `/auth/login` | GET, POST | User login with role-based redirect |
| `/auth/register` | GET, POST | Patient self-registration |
| `/auth/logout` | POST | User logout & session cleanup |

**Features:**
- Secure password hashing (Werkzeug)
- Flask-Login session management
- Role-based automatic redirect (admin/doctor/patient dashboard)
- Duplicate username/email prevention
- Password confirmation validation

---

### 2. **Admin Module** (`admin.py`)
**Routes:** 14  
**Access:** Admin Only

#### Department Management (2 routes)
- `/admin/departments` - View all departments (paginated)
- `/admin/department/add` - Create new department

#### Doctor Management (5 routes)
- `/admin/doctors` - View all doctors (paginated, searchable)
- `/admin/doctor/add` - Register new doctor
- `/admin/doctor/<id>/edit` - Edit doctor profile & name
- `/admin/doctor/<id>/toggle` - Activate/deactivate doctor
- Special: Doctor status affects system visibility

#### Patient Management (3 routes)
- `/admin/patients` - View all patients (paginated, searchable)
- `/admin/patient/<id>/view` - View patient details & appointment history
- `/admin/patient/<id>/toggle` - Activate/deactivate patient

#### Appointment & Search (4 routes)
- `/admin/appointments` - View all appointments (filterable by status)
- `/admin/appointment/<id>/view` - Appointment details
- `/admin/search/doctors` - Advanced doctor search
- `/admin/search/patients` - Advanced patient search

**Features:**
- Full CRUD operations on all entities
- Search functionality (username, email, department)
- Status filtering for appointments
- Bulk operations (deactivation)
- Pagination (10 items per page)

---

### 3. **Doctor Module** (`doctor.py`)
**Routes:** 9  
**Access:** Doctor Only

| Route | Purpose |
|-------|---------|
| `/doctor/dashboard` | View stats & upcoming appointments |
| `/doctor/appointments` | List all appointments (filterable) |
| `/doctor/appointment/<id>/details` | View appointment details |
| `/doctor/appointment/<id>/complete` | Mark appointment complete & add treatment |
| `/doctor/appointment/<id>/cancel` | Cancel appointment |
| `/doctor/patients` - List assigned patients (paginated, distinct) |
| `/doctor/patient/<id>/history` | View patient treatment history |
| `/doctor/availability` | Set availability for next 7 days |
| `/doctor/profile` | Edit own profile (phone, qualification) |

**Features:**
- Dashboard with KPI cards (today's appointments, upcoming, total patients, completed this month)
- Appointment management with status tracking
- Treatment recording with diagnosis, prescription, notes, follow-up scheduling
- Dynamic availability management (7-day rolling schedule)
- Patient history with treatment records
- Profile self-editing

**Data Models Used:**
- Appointment (read, update)
- Treatment (create, read, update)
- DoctorAvailability (create, read, update, delete)
- Patient (read via relationships)

---

### 4. **Patient Module** (`patient.py`)
**Routes:** 11  
**Access:** Patient Only

| Route | Purpose |
|-------|---------|
| `/patient/dashboard` | View upcoming appointments & available doctors |
| `/patient/search-doctors` | Find doctors by specialization or name |
| `/patient/doctor/<id>/profile` | View doctor details & availability |
| `/patient/appointment/book/<doctor_id>` | Book new appointment |
| `/patient/appointments` | View own appointments (filterable) |
| `/patient/appointment/<id>/view` | View appointment & treatment details |
| `/patient/appointment/<id>/cancel` | Cancel booked appointment |
| `/patient/appointment/<id>/reschedule` | Reschedule booked appointment |
| `/patient/treatment-history` | View all treatments & medical history |
| `/patient/profile` | Edit own profile (health info, contact) |
| `/patient/api/doctor-availability/<id>` | API endpoint for availability lookup |

**Features:**
- Doctor discovery by department or name
- Real-time availability checking (7-day window)
- Appointment booking with validation
- Appointment rescheduling & cancellation
- Treatment history viewing
- Profile management with health information
- AJAX API for dynamic availability loading
- Future date validation for appointments

**Data Models Used:**
- Appointment (create, read, update)
- DoctorAvailability (read)
- Doctor (read)
- Treatment (read)
- Patient (read, update)

---

### 5. **Main Module** (`main.py`)
**Routes:** 2  
**Access:** Public

| Route | Purpose |
|-------|---------|
| `/` | Home page (redirects authenticated users to dashboards) |
| `/about` | About page |

---

## ⚙️ Features by Role

### 👨‍💼 Admin Features

#### Dashboard
- Total doctors, patients, appointments count
- Upcoming appointments (7-day view)
- Recent appointments list

#### Department Management
- ✅ Create departments
- ✅ View all departments
- ✅ Categorize doctors by department

#### Doctor Management
- ✅ Add new doctors with credentials
- ✅ Edit doctor profiles
  - Edit doctor name (username)
  - Edit email
  - Edit phone
  - Edit qualification
  - Edit experience years
  - Edit department assignment
- ✅ View all doctors (with pagination, search)
- ✅ Activate/deactivate doctors
- ✅ Search doctors by name, email, or department

#### Patient Management
- ✅ View all patients (with pagination, search)
- ✅ View patient details & appointment history
- ✅ Activate/deactivate patients
- ✅ Search patients by username or email

#### Appointment Management
- ✅ View all appointments
- ✅ Filter appointments by status
- ✅ View appointment details
- ✅ Pagination & sorting

---

### 👨‍⚕️ Doctor Features

#### Dashboard
- 📊 Today's appointments count
- 📊 Upcoming appointments (7-day view)
- 📊 Total assigned patients
- 📊 Completed appointments this month
- Quick action buttons

#### Appointment Management
- ✅ View all appointments (filterable by status)
- ✅ View appointment details with patient info
- ✅ Complete appointments & record treatment
- ✅ Cancel appointments
- ✅ Add diagnosis, prescription, treatment notes
- ✅ Schedule follow-up appointments

#### Patient Management
- ✅ View list of assigned patients (distinct, paginated)
- ✅ View patient treatment history
- ✅ View past treatment records

#### Schedule Management
- ✅ Set availability for next 7 days
- ✅ Define start/end times for each day
- ✅ Toggle availability per day

#### Profile Management
- ✅ Edit email
- ✅ Edit phone
- ✅ Edit qualification
- ✅ View own profile

---

### 👤 Patient Features

#### Authentication
- ✅ Self-registration with email & phone
- ✅ Secure login
- ✅ Session management

#### Dashboard
- 📊 Upcoming appointments count
- 📊 Available doctors count (7-day window)
- 📊 Medical departments count
- Quick action buttons

#### Doctor Discovery
- ✅ Search doctors by specialization (department)
- ✅ Search doctors by name
- ✅ View doctor profiles with details
  - Name, email
  - Department & specialization
  - Phone, qualification
  - Years of experience
  - 7-day availability calendar

#### Appointment Booking
- ✅ Book appointments with available doctors
- ✅ Select appointment date (within 7 days)
- ✅ Select appointment time
- ✅ Add appointment reason/notes
- ✅ Real-time doctor availability checking
- ✅ Future date validation

#### Appointment Management
- ✅ View all own appointments
- ✅ Filter by status (Booked, Completed, Cancelled)
- ✅ View appointment details
- ✅ View treatment records for completed appointments
- ✅ Cancel booked appointments
- ✅ Reschedule booked appointments

#### Medical History
- ✅ View treatment history
- ✅ View diagnosis, prescription, treatment notes
- ✅ View follow-up recommendations
- ✅ Organized by appointment date

#### Profile Management
- ✅ Edit personal information
  - Email, phone
  - Address
- ✅ Edit health information
  - Date of birth
  - Gender
  - Blood group
  - Emergency contact
  - Medical history notes

---

## 🔌 API Endpoints

### Total Endpoints: 37

#### Authentication (3 endpoints)
```
POST   /auth/login              → Login with username/password
POST   /auth/register           → Register new patient account
POST   /auth/logout             → Logout & clear session
```

#### Admin (14 endpoints)
```
GET    /admin/dashboard         → Admin dashboard view
GET    /admin/departments       → View all departments
POST   /admin/department/add    → Create new department
GET    /admin/doctors           → View doctors (searchable, paginated)
POST   /admin/doctor/add        → Register new doctor
GET    /admin/doctor/<id>/edit  → Edit doctor form
POST   /admin/doctor/<id>/edit  → Update doctor profile
POST   /admin/doctor/<id>/toggle → Activate/deactivate doctor
GET    /admin/patients          → View patients (searchable, paginated)
GET    /admin/patient/<id>/view → View patient details
POST   /admin/patient/<id>/toggle → Activate/deactivate patient
GET    /admin/appointments      → View appointments (filterable)
GET    /admin/appointment/<id>/view → View appointment
GET    /admin/search/doctors    → Search doctors
GET    /admin/search/patients   → Search patients
```

#### Doctor (9 endpoints)
```
GET    /doctor/dashboard        → Doctor dashboard
GET    /doctor/appointments     → View doctor's appointments
GET    /doctor/appointment/<id>/details → Appointment details
GET    /doctor/appointment/<id>/complete → Complete appointment form
POST   /doctor/appointment/<id>/complete → Save appointment completion
POST   /doctor/appointment/<id>/cancel → Cancel appointment
GET    /doctor/patients         → View doctor's patients
GET    /doctor/patient/<id>/history → Patient treatment history
GET    /doctor/availability     → Availability form
POST   /doctor/availability     → Update availability
GET    /doctor/profile          → Profile form
POST   /doctor/profile          → Update profile
```

#### Patient (11 endpoints)
```
GET    /patient/dashboard       → Patient dashboard
GET    /patient/search-doctors  → Search doctors
GET    /patient/doctor/<id>/profile → Doctor profile & availability
GET    /patient/appointment/book/<id> → Book appointment form
POST   /patient/appointment/book/<id> → Save booking
GET    /patient/appointments    → View patient's appointments
GET    /patient/appointment/<id>/view → Appointment details
POST   /patient/appointment/<id>/cancel → Cancel appointment
GET    /patient/appointment/<id>/reschedule → Reschedule form
POST   /patient/appointment/<id>/reschedule → Save reschedule
GET    /patient/treatment-history → Medical history
GET    /patient/profile         → Profile form
POST   /patient/profile         → Update profile
GET    /patient/api/doctor-availability/<id> → API: Doctor availability JSON
```

#### Main (2 endpoints)
```
GET    /                        → Home page
GET    /about                   → About page
```

---

## 🛠️ Technology Stack

### Backend
- **Framework**: Flask 3.0.0
- **ORM**: SQLAlchemy 2.0.23
- **Database**: SQLite (suitable for hospitals, can scale to PostgreSQL)
- **Authentication**: Flask-Login 0.6.3
- **Password Security**: Werkzeug 3.0.1
- **Utilities**: python-dateutil 2.8.2

### Frontend
- **HTML5**: Semantic markup
- **CSS**: Bootstrap 5 (responsive design)
- **JavaScript**: Vanilla JS for interactivity
- **Icons**: Font Awesome 6

### Database Features
- **Indexes**: Optimized for common queries
  - Single indexes on username, email, department name, dates
  - Composite indexes on (appointment_date, doctor_id), (patient_id, appointment_date), (doctor_id, date)
- **Relationships**: Proper foreign key constraints
- **Cascade Operations**: Delete-orphan cascades for cleanup
- **Data Validation**: Column constraints & types

---

## 🔐 Security Features

### Authentication & Authorization
- ✅ Role-based access control (RBAC)
- ✅ Session management with Flask-Login
- ✅ Secure password hashing (Werkzeug bcrypt)
- ✅ CSRF protection ready
- ✅ SQL injection prevention (SQLAlchemy ORM)

### Data Integrity
- ✅ Unique constraints on usernames, emails
- ✅ Foreign key relationships
- ✅ Cascade delete operations
- ✅ Type validation at ORM level

### Business Logic
- ✅ Future date validation for appointments
- ✅ Doctor availability checking
- ✅ Appointment status management
- ✅ Treatment follow-up tracking

---

## 📊 Performance Optimizations

### Database Indexes
- Single-column indexes on frequently filtered fields
- Composite indexes for multi-column queries
- Proper foreign key indexing

### Query Optimization
- Lazy loading relationships
- Efficient filtering with ORM
- Pagination for large result sets (10 items/page)
- Distinct queries for related entities

### Caching Opportunities (Future)
- Doctor availability (7-day cache)
- Department list (static data cache)
- Search results caching

---

## 📈 Scalability Considerations

### Current State
- SQLite database (suitable for small to medium hospitals)
- Single-server deployment

### Future Enhancements
- **Database Migration**: PostgreSQL for larger scale
- **Caching**: Redis for session & data caching
- **Task Queue**: Celery for appointment reminders
- **API**: RESTful API for mobile apps
- **Search**: Elasticsearch for advanced search
- **Monitoring**: Logging & analytics dashboard

---

## 🚀 Deployment

### Development
```bash
python run.py              # Runs on http://localhost:5000
```

### Production Ready
- WSGI server (Gunicorn)
- Reverse proxy (Nginx)
- SSL/TLS encryption
- Environment-based configuration

---

## 📝 Database Initialization

**Script**: `init_db.py`  
**Purpose**: Initialize database with default admin user  
**Default Admin:**
- Username: `admin`
- Password: `admin123` (should be changed)
- Role: `admin`

---

## 🎓 Code Quality

### Standards Met
- ✅ DRY (Don't Repeat Yourself)
- ✅ SOLID principles adherence
- ✅ Proper error handling
- ✅ Input validation on all forms
- ✅ Database constraint enforcement
- ✅ Role-based access decorators

### Recent Fixes (v1.2)
- ✅ Fixed SQLAlchemy Query object misuse
- ✅ Fixed Jinja2 template slicing errors
- ✅ Fixed date type validation in SQLite
- ✅ Added comprehensive null checks in templates
- ✅ Optimized pagination handling

---

## 📞 Support & Maintenance

**System Requirements:**
- Python 3.9+
- 100MB disk space
- Browser with JavaScript enabled

**Tested Browsers:**
- Chrome 90+
- Firefox 88+
- Safari 14+
- Edge 90+

**Maintenance Tasks:**
- Regular database backups
- Log monitoring
- Performance tuning
- Security patches

---

*End of Architecture Document*
