#!/usr/bin/env python
"""
Script to completely reset the database by dropping all tables and running fresh migrations.
"""
import os
import sys
from pathlib import Path

# Add the backend directory to Python path
BASE_DIR = Path(__file__).resolve().parent
sys.path.append(str(BASE_DIR))

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'eld_log_project.settings.development')

import django
django.setup()

from django.db import connection
from django.core.management import execute_from_command_line

def reset_database():
    """Completely reset the database by dropping all tables."""
    print("=" * 60)
    print("COMPLETELY RESETTING DATABASE")
    print("=" * 60)
    
    try:
        with connection.cursor() as cursor:
            # Get all tables in the public schema
            cursor.execute("""
                SELECT tablename 
                FROM pg_tables 
                WHERE schemaname = 'public' 
                ORDER BY tablename
            """)
            tables = cursor.fetchall()
            
            if tables:
                print(f"[INFO] Found {len(tables)} tables to drop:")
                for table in tables:
                    print(f"  - {table[0]}")
                
                # Drop all tables with CASCADE to handle dependencies
                print("\n[INFO] Dropping all tables...")
                for table in tables:
                    try:
                        cursor.execute(f'DROP TABLE IF EXISTS "{table[0]}" CASCADE')
                        print(f"[SUCCESS] Dropped table: {table[0]}")
                    except Exception as e:
                        print(f"[WARNING] Could not drop table {table[0]}: {e}")
                
                print("\n[SUCCESS] All tables dropped successfully!")
            else:
                print("[INFO] No tables found to drop")
            
            # Also drop any sequences
            cursor.execute("""
                SELECT sequencename 
                FROM pg_sequences 
                WHERE schemaname = 'public'
            """)
            sequences = cursor.fetchall()
            
            if sequences:
                print(f"\n[INFO] Found {len(sequences)} sequences to drop:")
                for seq in sequences:
                    try:
                        cursor.execute(f'DROP SEQUENCE IF EXISTS "{seq[0]}" CASCADE')
                        print(f"[SUCCESS] Dropped sequence: {seq[0]}")
                    except Exception as e:
                        print(f"[WARNING] Could not drop sequence {seq[0]}: {e}")
            
            # Reset migration history (if table exists)
            print("\n[INFO] Resetting migration history...")
            try:
                cursor.execute("DELETE FROM django_migrations")
                print("[SUCCESS] Migration history reset")
            except Exception as e:
                print(f"[INFO] Migration history table doesn't exist: {e}")
            
        return True
        
    except Exception as e:
        print(f"[ERROR] Database reset failed: {e}")
        return False

def run_fresh_migrations():
    """Run fresh migrations after database reset."""
    print("\n" + "=" * 60)
    print("RUNNING FRESH MIGRATIONS")
    print("=" * 60)
    
    try:
        # Run migrations
        print("[INFO] Running migrations...")
        execute_from_command_line(['manage.py', 'migrate'])
        print("[SUCCESS] All migrations applied successfully!")
        
        # Verify tables were created
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT tablename 
                FROM pg_tables 
                WHERE schemaname = 'public' 
                ORDER BY tablename
            """)
            tables = cursor.fetchall()
            print(f"\n[SUCCESS] Database now has {len(tables)} tables:")
            for table in tables:
                print(f"  - {table[0]}")
        
        return True
        
    except Exception as e:
        print(f"[ERROR] Migration failed: {e}")
        return False

def main():
    """Main function to reset database and run migrations."""
    print("[START] Starting complete database reset and migration")
    print("=" * 80)
    
    # Reset database
    if not reset_database():
        print("\n[ERROR] Database reset failed. Aborting.")
        sys.exit(1)
    
    # Run fresh migrations
    if not run_fresh_migrations():
        print("\n[ERROR] Migration failed. Aborting.")
        sys.exit(1)
    
    print("\n" + "=" * 80)
    print("[COMPLETE] Database reset and migration completed successfully!")
    print("=" * 80)

if __name__ == '__main__':
    main()
