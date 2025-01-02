#!/usr/bin/env python
"""
Database management utility for ELD Log Project.
Supports SQLite, MySQL, and PostgreSQL databases.
"""
import os
import sys
import django
from pathlib import Path

# Add the backend directory to Python path
BASE_DIR = Path(__file__).resolve().parent
sys.path.append(str(BASE_DIR))

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'eld_log_project.settings.development')
django.setup()

from django.core.management import execute_from_command_line
from django.db import connection
from django.conf import settings


def show_database_info():
    """Display current database configuration."""
    db_config = settings.DATABASES['default']
    print("Current Database Configuration:")
    print(f"  Engine: {db_config['ENGINE']}")
    print(f"  Name: {db_config['NAME']}")
    print(f"  Host: {db_config.get('HOST', 'N/A')}")
    print(f"  Port: {db_config.get('PORT', 'N/A')}")
    print(f"  User: {db_config.get('USER', 'N/A')}")
    
    # Check if using DATABASE_URL
    database_url = os.getenv('DATABASE_URL')
    if database_url:
        print(f"  Source: DATABASE_URL")
        # Mask password in URL for display
        from urllib.parse import urlparse
        parsed = urlparse(database_url)
        if parsed.password:
            masked_url = database_url.replace(f":{parsed.password}@", ":***@")
            print(f"  URL: {masked_url}")
    else:
        print(f"  Source: Individual parameters")
    print()


def test_database_connection():
    """Test database connection."""
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            result = cursor.fetchone()
            if result:
                print("✅ Database connection successful!")
                return True
    except Exception as e:
        print(f"❌ Database connection failed: {e}")
        return False


def create_database():
    """Create database if it doesn't exist (for MySQL/PostgreSQL)."""
    db_config = settings.DATABASES['default']
    engine = db_config['ENGINE']
    
    if 'sqlite' in engine:
        print("SQLite database will be created automatically.")
        return True
    
    try:
        if 'mysql' in engine:
            import MySQLdb
            # Connect to MySQL server (without specifying database)
            conn = MySQLdb.connect(
                host=db_config['HOST'],
                port=int(db_config['PORT']),
                user=db_config['USER'],
                passwd=db_config['PASSWORD']
            )
            cursor = conn.cursor()
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS `{db_config['NAME']}`")
            cursor.close()
            conn.close()
            print(f"✅ MySQL database '{db_config['NAME']}' created successfully!")
            
        elif 'postgresql' in engine:
            import psycopg2
            from psycopg2.extensions import ISOLATION_LEVEL_AUTOCOMMIT
            
            # Connect to PostgreSQL server (without specifying database)
            conn = psycopg2.connect(
                host=db_config['HOST'],
                port=db_config['PORT'],
                user=db_config['USER'],
                password=db_config['PASSWORD']
            )
            conn.set_isolation_level(ISOLATION_LEVEL_AUTOCOMMIT)
            cursor = conn.cursor()
            cursor.execute(f"CREATE DATABASE {db_config['NAME']}")
            cursor.close()
            conn.close()
            print(f"✅ PostgreSQL database '{db_config['NAME']}' created successfully!")
            
        return True
    except Exception as e:
        print(f"❌ Failed to create database: {e}")
        return False


def run_migrations():
    """Run Django migrations."""
    print("Running migrations...")
    execute_from_command_line(['manage.py', 'migrate'])


def create_superuser():
    """Create a superuser."""
    print("Creating superuser...")
    execute_from_command_line(['manage.py', 'createsuperuser'])


def main():
    """Main function."""
    print("ELD Log Project - Database Management")
    print("=" * 40)
    
    # Show current configuration
    show_database_info()
    
    # Test connection
    if not test_database_connection():
        print("\nAttempting to create database...")
        if create_database():
            print("Retesting connection...")
            test_database_connection()
        else:
            print("Please check your database configuration and try again.")
            return
    
    # Run migrations
    print("\nRunning migrations...")
    run_migrations()
    
    print("\n✅ Database setup complete!")
    print("\nNext steps:")
    print("1. Create a superuser: python manage.py createsuperuser")
    print("2. Run the development server: python manage.py runserver")


if __name__ == '__main__':
    main()
