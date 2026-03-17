# Configuration Example
# Copy this file to config.py and update with your actual credentials
# IMPORTANT: Never commit config.py with real passwords to version control!

class Config:
    """Base configuration"""
    # Database Configuration
    # Format: mysql+mysqlconnector://username:password@host:port/database_name
    SQLALCHEMY_DATABASE_URI = 'mysql+mysqlconnector://root:YOUR_PASSWORD_HERE@localhost/ecommerce_api'
    
    # SQLAlchemy settings
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Flask settings
    DEBUG = True
    SECRET_KEY = 'your-secret-key-here'  # Change this for production!


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True


class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    # In production, use environment variables:
    # SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URL')


# Usage in app.py:
# from config import DevelopmentConfig
# app.config.from_object(DevelopmentConfig)
