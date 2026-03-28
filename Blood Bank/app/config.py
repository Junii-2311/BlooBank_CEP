"""
Configuration Settings for Blood Bank Management System
Update these values according to your environment
"""

import os
from dotenv import load_dotenv

# Load environment variables from .env file if exists
load_dotenv()


class Config:
    """Base configuration class"""
    
    # Flask settings
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'blood-bank-secret-key-2024'
    
    # Database settings - Microsoft SQL Server
    DB_SERVER = os.environ.get('DB_SERVER') or r'JUNAID\SQLEXPRESS'
    DB_NAME = os.environ.get('DB_NAME') or 'blood_bank_management'
    DB_DRIVER = os.environ.get('DB_DRIVER') or 'ODBC Driver 18 for SQL Server'
    # Windows Authentication (no username/password needed)
    DB_TRUSTED_CONNECTION = os.environ.get('DB_TRUSTED_CONNECTION') or 'yes'
    
    # Session settings
    SESSION_TYPE = 'filesystem'
    PERMANENT_SESSION_LIFETIME = 3600  # 1 hour


class DevelopmentConfig(Config):
    """Development configuration"""
    DEBUG = True
    

class ProductionConfig(Config):
    """Production configuration"""
    DEBUG = False
    

# Configuration dictionary
config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
