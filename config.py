import os
from datetime import time

class Config:
    """Application configuration"""
    
    # Base directory
    BASE_DIR = os.path.abspath(os.path.dirname(__file__))
    
    # Secret key for session management
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    
    # Database configuration
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL') or \
        'sqlite:///' + os.path.join(BASE_DIR, 'database', 'attendance.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Upload folders
    UPLOAD_FOLDER = os.path.join(BASE_DIR, 'static', 'faces')
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
    
    # Face recognition settings
    FACE_RECOGNITION_TOLERANCE = 0.6  # Lower is more strict
    FACE_SAMPLES_PER_EMPLOYEE = 5     # Number of face images to capture
    
    # Office hours configuration
    OFFICE_START_TIME = time(9, 0)    # 9:00 AM
    OFFICE_END_TIME = time(17, 0)     # 5:00 PM
    
    # Camera settings
    CAMERA_INDEX = 0  # 0 for laptop webcam, change for external camera
    
    # Admin credentials (default - should be changed)
    DEFAULT_ADMIN_EMAIL = 'admin@system.com'
    DEFAULT_ADMIN_PASSWORD = 'admin123'
    
    # Pagination
    ITEMS_PER_PAGE = 10
