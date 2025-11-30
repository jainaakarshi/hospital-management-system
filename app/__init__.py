from flask import Flask
from flask_login import LoginManager
from app.models import db, User, Admin
from app.config import config
import os


login_manager = LoginManager()


def create_app(config_name=None):
    """Application Factory"""
    if config_name is None:
        config_name = os.environ.get('FLASK_ENV', 'development')
    
    app = Flask(__name__, template_folder='templates', static_folder='static')
    
    # Load configuration
    app.config.from_object(config[config_name])
    
    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    login_manager.login_message = 'Please log in to access this page.'
    
    # Create uploads folder if it doesn't exist
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    
    # User loader for Flask-Login
    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))
    
    # Register blueprints
    from app.routes import auth, admin, doctor, patient, main
    
    app.register_blueprint(main.bp)
    app.register_blueprint(auth.bp)
    app.register_blueprint(admin.bp)
    app.register_blueprint(doctor.bp)
    app.register_blueprint(patient.bp)
    
    # Initialize database and create tables
    with app.app_context():
        db.create_all()
        create_admin_user()
    
    return app


def create_admin_user():
    """Create default admin user if not exists"""
    admin_user = User.query.filter_by(username='admin').first()
    
    if not admin_user:
        admin_user = User(
            username='admin',
            email='admin@hospital.com',
            role='admin',
            is_active=True
        )
        admin_user.set_password('admin123')  # Default password - should be changed
        
        db.session.add(admin_user)
        db.session.commit()
        
        # Create admin profile
        admin_profile = Admin(user_id=admin_user.id, phone='1234567890')
        db.session.add(admin_profile)
        db.session.commit()
        
        print("Default admin user created: admin / admin123")
