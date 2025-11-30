#!/usr/bin/env python
"""
Hospital Management System - Flask Application Entry Point
"""
import os
import sys
from app import create_app

# Create Flask app
app = create_app()

if __name__ == '__main__':
    # Run the development server
    app.run(debug=True, host='0.0.0.0', port=5000)
