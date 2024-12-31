#!/usr/bin/env python
"""
Test database URL parsing and configuration.
Demonstrates all supported database URL formats.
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

from eld_log_project.settings.base import get_database_config, parse_database_url


def test_database_urls():
    """Test various DATABASE_URL formats."""
    print("ELD Log Project - Database URL Testing")
    print("=" * 50)
    
    # Test cases for different database URLs
    test_cases = [
        {
            'name': 'SQLite (file)',
            'url': 'sqlite:///db.sqlite3',
            'description': 'Local SQLite database file'
        },
        {
            'name': 'SQLite (absolute path)',
            'url': 'sqlite:///C:/path/to/database.db',
            'description': 'SQLite with absolute path'
        },
        {
            'name': 'MySQL (local)',
            'url': 'mysql://root:password@localhost:3306/eld_log_db',
            'description': 'Local MySQL database'
        },
        {
            'name': 'MySQL (XAMPP)',
            'url': 'mysql://root:@localhost:3306/eld_log_db',
            'description': 'XAMPP MySQL (no password)'
        },
        {
            'name': 'PostgreSQL (local)',
            'url': 'postgresql://postgres:password@localhost:5432/eld_log_db',
            'description': 'Local PostgreSQL database'
        },
        {
            'name': 'PostgreSQL (Supabase)',
            'url': 'postgresql://postgres:supabase_password@db.project_ref.supabase.co:5432/postgres',
            'description': 'Supabase cloud PostgreSQL'
        },
        {
            'name': 'PostgreSQL (Heroku)',
            'url': 'postgresql://user:password@ec2-xx-xx-xx-xx.compute-1.amazonaws.com:5432/database',
            'description': 'Heroku PostgreSQL (example)'
        },
        {
            'name': 'PostgreSQL (Railway)',
            'url': 'postgresql://postgres:password@containers-us-west-xxx.railway.app:5432/railway',
            'description': 'Railway PostgreSQL (example)'
        }
    ]
    
    for test_case in test_cases:
        print(f"\n{test_case['name']}")
        print("-" * 30)
        print(f"URL: {test_case['url']}")
        print(f"Description: {test_case['description']}")
        
        try:
            # Set the DATABASE_URL environment variable
            os.environ['DATABASE_URL'] = test_case['url']
            
            # Get database configuration
            config = get_database_config()
            db_config = config['default']
            
            print(f"✅ Parsed successfully:")
            print(f"  Engine: {db_config['ENGINE']}")
            print(f"  Name: {db_config['NAME']}")
            print(f"  Host: {db_config.get('HOST', 'N/A')}")
            print(f"  Port: {db_config.get('PORT', 'N/A')}")
            print(f"  User: {db_config.get('USER', 'N/A')}")
            
        except Exception as e:
            print(f"❌ Error: {e}")
        
        # Clear DATABASE_URL for next test
        if 'DATABASE_URL' in os.environ:
            del os.environ['DATABASE_URL']


def test_individual_parameters():
    """Test individual parameter configuration."""
    print(f"\n{'='*50}")
    print("Individual Parameter Configuration")
    print(f"{'='*50}")
    
    # Test SQLite
    print("\n1. SQLite (Default)")
    print("-" * 20)
    os.environ['DATABASE_TYPE'] = 'sqlite'
    if 'DATABASE_URL' in os.environ:
        del os.environ['DATABASE_URL']
    
    config = get_database_config()
    db_config = config['default']
    print(f"Engine: {db_config['ENGINE']}")
    print(f"Name: {db_config['NAME']}")
    
    # Test MySQL
    print("\n2. MySQL (Individual Parameters)")
    print("-" * 30)
    os.environ['DATABASE_TYPE'] = 'mysql'
    os.environ['MYSQL_DATABASE'] = 'eld_log_db'
    os.environ['MYSQL_USER'] = 'root'
    os.environ['MYSQL_PASSWORD'] = 'password'
    os.environ['MYSQL_HOST'] = 'localhost'
    os.environ['MYSQL_PORT'] = '3306'
    
    config = get_database_config()
    db_config = config['default']
    print(f"Engine: {db_config['ENGINE']}")
    print(f"Name: {db_config['NAME']}")
    print(f"Host: {db_config['HOST']}")
    print(f"Port: {db_config['PORT']}")
    print(f"User: {db_config['USER']}")
    
    # Test PostgreSQL
    print("\n3. PostgreSQL (Individual Parameters)")
    print("-" * 35)
    os.environ['DATABASE_TYPE'] = 'postgresql'
    os.environ['POSTGRES_DATABASE'] = 'eld_log_db'
    os.environ['POSTGRES_USER'] = 'postgres'
    os.environ['POSTGRES_PASSWORD'] = 'password'
    os.environ['POSTGRES_HOST'] = 'localhost'
    os.environ['POSTGRES_PORT'] = '5432'
    
    config = get_database_config()
    db_config = config['default']
    print(f"Engine: {db_config['ENGINE']}")
    print(f"Name: {db_config['NAME']}")
    print(f"Host: {db_config['HOST']}")
    print(f"Port: {db_config['PORT']}")
    print(f"User: {db_config['USER']}")


def test_priority():
    """Test DATABASE_URL priority over individual parameters."""
    print(f"\n{'='*50}")
    print("Priority Testing (DATABASE_URL vs Individual Parameters)")
    print(f"{'='*50}")
    
    # Set individual parameters
    os.environ['DATABASE_TYPE'] = 'mysql'
    os.environ['MYSQL_DATABASE'] = 'individual_db'
    os.environ['MYSQL_USER'] = 'individual_user'
    os.environ['MYSQL_PASSWORD'] = 'individual_password'
    os.environ['MYSQL_HOST'] = 'individual_host'
    os.environ['MYSQL_PORT'] = '3306'
    
    # Set DATABASE_URL (should take priority)
    os.environ['DATABASE_URL'] = 'postgresql://url_user:url_password@url_host:5432/url_database'
    
    config = get_database_config()
    db_config = config['default']
    
    print("Configuration with both DATABASE_URL and individual parameters:")
    print(f"Engine: {db_config['ENGINE']} (should be PostgreSQL from URL)")
    print(f"Name: {db_config['NAME']} (should be 'url_database' from URL)")
    print(f"Host: {db_config['HOST']} (should be 'url_host' from URL)")
    print(f"User: {db_config['USER']} (should be 'url_user' from URL)")
    
    # Clear DATABASE_URL to test individual parameters
    del os.environ['DATABASE_URL']
    config = get_database_config()
    db_config = config['default']
    
    print("\nConfiguration with only individual parameters:")
    print(f"Engine: {db_config['ENGINE']} (should be MySQL from individual params)")
    print(f"Name: {db_config['NAME']} (should be 'individual_db' from individual params)")
    print(f"Host: {db_config['HOST']} (should be 'individual_host' from individual params)")
    print(f"User: {db_config['USER']} (should be 'individual_user' from individual params)")


def main():
    """Run all database configuration tests."""
    test_database_urls()
    test_individual_parameters()
    test_priority()
    
    print(f"\n{'='*50}")
    print("Database Configuration Testing Complete!")
    print(f"{'='*50}")
    
    print("\nUsage Examples:")
    print("1. For local development: Use individual parameters")
    print("2. For production/cloud: Use DATABASE_URL")
    print("3. For Heroku/Railway: DATABASE_URL is auto-provided")
    print("4. For Supabase: Use PostgreSQL DATABASE_URL format")


if __name__ == '__main__':
    main()
