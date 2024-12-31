#!/usr/bin/env python
"""
Database switching demonstration script.
Shows how to switch between SQLite, MySQL, and PostgreSQL.
"""
import os
import sys
from pathlib import Path

# Add the backend directory to Python path
BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))

def demonstrate_database_switching():
    """Demonstrate database configuration switching."""
    print("ELD Log Project - Database Switching Demo")
    print("=" * 50)
    
    # Set Django settings
    os.environ['DJANGO_SETTINGS_MODULE'] = 'eld_log_project.settings.development'
    
    import django
    django.setup()
    
    from eld_log_project.settings.base import get_database_config
    
    # Test SQLite configuration
    print("\n1. SQLite Configuration (Default)")
    print("-" * 30)
    os.environ['DATABASE_TYPE'] = 'sqlite'
    config = get_database_config()
    print(f"Engine: {config['default']['ENGINE']}")
    print(f"Database: {config['default']['NAME']}")
    
    # Test MySQL configuration
    print("\n2. MySQL Configuration (XAMPP)")
    print("-" * 30)
    os.environ['DATABASE_TYPE'] = 'mysql'
    os.environ['MYSQL_DATABASE'] = 'eld_log_db'
    os.environ['MYSQL_USER'] = 'root'
    os.environ['MYSQL_PASSWORD'] = ''
    os.environ['MYSQL_HOST'] = 'localhost'
    os.environ['MYSQL_PORT'] = '3306'
    
    config = get_database_config()
    print(f"Engine: {config['default']['ENGINE']}")
    print(f"Database: {config['default']['NAME']}")
    print(f"Host: {config['default']['HOST']}")
    print(f"Port: {config['default']['PORT']}")
    print(f"User: {config['default']['USER']}")
    
    # Test PostgreSQL configuration
    print("\n3. PostgreSQL Configuration (Local)")
    print("-" * 30)
    os.environ['DATABASE_TYPE'] = 'postgresql'
    os.environ['POSTGRES_DATABASE'] = 'eld_log_db'
    os.environ['POSTGRES_USER'] = 'postgres'
    os.environ['POSTGRES_PASSWORD'] = 'password'
    os.environ['POSTGRES_HOST'] = 'localhost'
    os.environ['POSTGRES_PORT'] = '5432'
    
    config = get_database_config()
    print(f"Engine: {config['default']['ENGINE']}")
    print(f"Database: {config['default']['NAME']}")
    print(f"Host: {config['default']['HOST']}")
    print(f"Port: {config['default']['PORT']}")
    print(f"User: {config['default']['USER']}")
    
    # Test Supabase configuration
    print("\n4. Supabase Configuration (Cloud PostgreSQL)")
    print("-" * 30)
    os.environ['DATABASE_TYPE'] = 'postgresql'
    os.environ['POSTGRES_DATABASE'] = 'postgres'
    os.environ['POSTGRES_USER'] = 'postgres'
    os.environ['POSTGRES_PASSWORD'] = 'your_supabase_password'
    os.environ['POSTGRES_HOST'] = 'db.your_project_ref.supabase.co'
    os.environ['POSTGRES_PORT'] = '5432'
    
    config = get_database_config()
    print(f"Engine: {config['default']['ENGINE']}")
    print(f"Database: {config['default']['NAME']}")
    print(f"Host: {config['default']['HOST']}")
    print(f"Port: {config['default']['PORT']}")
    print(f"User: {config['default']['USER']}")
    
    print("\n" + "=" * 50)
    print("Database switching demonstration complete!")
    print("=" * 50)
    
    print("\nTo use a specific database:")
    print("1. Create a .env file with your database settings")
    print("2. Set DATABASE_TYPE to 'sqlite', 'mysql', or 'postgresql'")
    print("3. Set the appropriate database credentials")
    print("4. Run: python manage.py migrate")
    print("5. Run: python manage.py runserver")


if __name__ == '__main__':
    demonstrate_database_switching()
