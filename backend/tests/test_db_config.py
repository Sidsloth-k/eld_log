#!/usr/bin/env python
"""
Test database configuration for different database types.
"""
import os
import sys
from pathlib import Path

# Add the backend directory to Python path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'eld_log_project.settings.development')

import django
django.setup()

from django.conf import settings
from django.db import connection


def test_database_config(db_type):
    """Test database configuration for a specific type."""
    print(f"\n{'='*50}")
    print(f"Testing {db_type.upper()} Configuration")
    print(f"{'='*50}")
    
    # Set environment variable
    os.environ['DATABASE_TYPE'] = db_type
    
    # Reload settings
    from importlib import reload
    import eld_log_project.settings.base
    reload(eld_log_project.settings.base)
    
    # Get database config
    db_config = eld_log_project.settings.base.get_database_config()
    
    print(f"Database Engine: {db_config['default']['ENGINE']}")
    print(f"Database Name: {db_config['default']['NAME']}")
    print(f"Host: {db_config['default'].get('HOST', 'N/A')}")
    print(f"Port: {db_config['default'].get('PORT', 'N/A')}")
    print(f"User: {db_config['default'].get('USER', 'N/A')}")
    
    # Test connection
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            result = cursor.fetchone()
            if result:
                print("✅ Connection successful!")
            else:
                print("❌ Connection failed!")
    except Exception as e:
        print(f"❌ Connection error: {e}")


def main():
    """Test all database configurations."""
    print("ELD Log Project - Database Configuration Test")
    
    # Test SQLite (default)
    test_database_config('sqlite')
    
    # Test MySQL
    test_database_config('mysql')
    
    # Test PostgreSQL
    test_database_config('postgresql')
    
    print(f"\n{'='*50}")
    print("Configuration Test Complete")
    print(f"{'='*50}")


if __name__ == '__main__':
    main()
