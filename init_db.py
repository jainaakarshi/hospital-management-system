#!/usr/bin/env python
"""
Initialize Hospital Management System Database
"""
import os
import sys

# Add the current directory to the path
sys.path.insert(0, os.path.dirname(__file__))

# Set Flask environment
os.environ['FLASK_ENV'] = 'development'

print("Installing compatible packages...")
os.system(f"{sys.executable} -m pip install SQLAlchemy==2.0.23 --upgrade")

print("\nInitializing application...")
try:
    from app import create_app
    app = create_app()
    print("✓ Application created successfully!")
    print("✓ Database initialized!")
    print("\n" + "="*50)
    print("Hospital Management System Ready!")
    print("="*50)
    print("\nAdmin Credentials:")
    print("  Username: admin")
    print("  Password: admin123")
    print("\nTo start the server, run: python run.py")
    print("="*50)
except Exception as e:
    print(f"✗ Error: {e}")
    import traceback
    traceback.print_exc()
    sys.exit(1)
