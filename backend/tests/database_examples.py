#!/usr/bin/env python
"""
Database configuration examples for different deployment scenarios.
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

from eld_log_project.settings.base import get_database_config


def example_local_development():
    """Example for local development with individual parameters."""
    print("Local Development Example")
    print("=" * 30)
    
    # Clear any existing DATABASE_URL
    if 'DATABASE_URL' in os.environ:
        del os.environ['DATABASE_URL']
    
    # Set individual parameters for local development
    os.environ['DATABASE_TYPE'] = 'sqlite'  # or 'mysql', 'postgresql'
    
    # For MySQL (XAMPP)
    # os.environ['MYSQL_DATABASE'] = 'eld_log_db'
    # os.environ['MYSQL_USER'] = 'root'
    # os.environ['MYSQL_PASSWORD'] = ''
    # os.environ['MYSQL_HOST'] = 'localhost'
    # os.environ['MYSQL_PORT'] = '3306'
    
    # For PostgreSQL (local)
    # os.environ['POSTGRES_DATABASE'] = 'eld_log_db'
    # os.environ['POSTGRES_USER'] = 'postgres'
    # os.environ['POSTGRES_PASSWORD'] = 'password'
    # os.environ['POSTGRES_HOST'] = 'localhost'
    # os.environ['POSTGRES_PORT'] = '5432'
    
    config = get_database_config()
    db_config = config['default']
    
    print(f"Engine: {db_config['ENGINE']}")
    print(f"Database: {db_config['NAME']}")
    print(f"Host: {db_config.get('HOST', 'N/A')}")
    print(f"Port: {db_config.get('PORT', 'N/A')}")
    print(f"User: {db_config.get('USER', 'N/A')}")


def example_supabase():
    """Example for Supabase deployment."""
    print("\nSupabase Example")
    print("=" * 20)
    
    # Supabase provides DATABASE_URL automatically
    # You can also set it manually for testing
    os.environ['DATABASE_URL'] = 'postgresql://postgres:your_password@db.your_project_ref.supabase.co:5432/postgres'
    
    config = get_database_config()
    db_config = config['default']
    
    print(f"Engine: {db_config['ENGINE']}")
    print(f"Database: {db_config['NAME']}")
    print(f"Host: {db_config['HOST']}")
    print(f"Port: {db_config['PORT']}")
    print(f"User: {db_config['USER']}")


def example_heroku():
    """Example for Heroku deployment."""
    print("\nHeroku Example")
    print("=" * 15)
    
    # Heroku automatically provides DATABASE_URL
    # This is what it would look like
    os.environ['DATABASE_URL'] = 'postgresql://user:password@ec2-xx-xx-xx-xx.compute-1.amazonaws.com:5432/database'
    
    config = get_database_config()
    db_config = config['default']
    
    print(f"Engine: {db_config['ENGINE']}")
    print(f"Database: {db_config['NAME']}")
    print(f"Host: {db_config['HOST']}")
    print(f"Port: {db_config['PORT']}")
    print(f"User: {db_config['USER']}")


def example_railway():
    """Example for Railway deployment."""
    print("\nRailway Example")
    print("=" * 15)
    
    # Railway automatically provides DATABASE_URL
    # This is what it would look like
    os.environ['DATABASE_URL'] = 'postgresql://postgres:password@containers-us-west-xxx.railway.app:5432/railway'
    
    config = get_database_config()
    db_config = config['default']
    
    print(f"Engine: {db_config['ENGINE']}")
    print(f"Database: {db_config['NAME']}")
    print(f"Host: {db_config['HOST']}")
    print(f"Port: {db_config['PORT']}")
    print(f"User: {db_config['USER']}")


def example_mysql_xampp():
    """Example for MySQL with XAMPP."""
    print("\nMySQL XAMPP Example")
    print("=" * 20)
    
    # Clear DATABASE_URL to use individual parameters
    if 'DATABASE_URL' in os.environ:
        del os.environ['DATABASE_URL']
    
    # Set MySQL parameters
    os.environ['DATABASE_TYPE'] = 'mysql'
    os.environ['MYSQL_DATABASE'] = 'eld_log_db'
    os.environ['MYSQL_USER'] = 'root'
    os.environ['MYSQL_PASSWORD'] = ''  # No password for XAMPP default
    os.environ['MYSQL_HOST'] = 'localhost'
    os.environ['MYSQL_PORT'] = '3306'
    
    config = get_database_config()
    db_config = config['default']
    
    print(f"Engine: {db_config['ENGINE']}")
    print(f"Database: {db_config['NAME']}")
    print(f"Host: {db_config['HOST']}")
    print(f"Port: {db_config['PORT']}")
    print(f"User: {db_config['USER']}")


def example_mysql_url():
    """Example for MySQL using DATABASE_URL."""
    print("\nMySQL URL Example")
    print("=" * 18)
    
    # Use DATABASE_URL for MySQL
    os.environ['DATABASE_URL'] = 'mysql://root:password@localhost:3306/eld_log_db'
    
    config = get_database_config()
    db_config = config['default']
    
    print(f"Engine: {db_config['ENGINE']}")
    print(f"Database: {db_config['NAME']}")
    print(f"Host: {db_config['HOST']}")
    print(f"Port: {db_config['PORT']}")
    print(f"User: {db_config['USER']}")


def main():
    """Run all examples."""
    print("ELD Log Project - Database Configuration Examples")
    print("=" * 50)
    
    example_local_development()
    example_supabase()
    example_heroku()
    example_railway()
    example_mysql_xampp()
    example_mysql_url()
    
    print("\n" + "=" * 50)
    print("Configuration Examples Complete!")
    print("=" * 50)
    
    print("\nKey Points:")
    print("1. DATABASE_URL takes priority over individual parameters")
    print("2. Use individual parameters for local development")
    print("3. Use DATABASE_URL for production/cloud deployments")
    print("4. Heroku, Railway, and Supabase provide DATABASE_URL automatically")
    print("5. You can mix both approaches in the same .env file")


if __name__ == '__main__':
    main()
