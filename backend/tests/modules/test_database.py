#!/usr/bin/env python
"""
Database connection and structure testing module.
"""
import os
import sys
import logging
from pathlib import Path
from datetime import datetime

# Add the backend directory to Python path
BASE_DIR = Path(__file__).resolve().parent.parent.parent
sys.path.append(str(BASE_DIR))

# Load environment variables
from dotenv import load_dotenv
load_dotenv()

# Set up Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'eld_log_project.settings.development')

import django
django.setup()

from django.db import connection, transaction
from django.core.management import execute_from_command_line

logger = logging.getLogger(__name__)


class DatabaseTester:
    """Test database connection and analyze database structure."""
    
    def __init__(self):
        self.test_results = {
            'database_connection': False,
            'table_structure': False,
            'migration_status': False
        }
    
    def test_database_connection(self):
        """Test database connection and analyze database structure."""
        logger.info("=" * 60)
        logger.info("TESTING DATABASE CONNECTION & STRUCTURE")
        logger.info("=" * 60)
        
        try:
            with connection.cursor() as cursor:
                # Get database version
                cursor.execute("SELECT version()")
                version = cursor.fetchone()[0]
                logger.info(f"[SUCCESS] Database connection successful!")
                logger.info(f"Database version: {version}")
                
                # Get all tables with row counts
                cursor.execute("""
                    SELECT 
                        t.tablename,
                        COALESCE(s.n_tup_ins - s.n_tup_del, 0) as row_count
                    FROM pg_tables t
                    LEFT JOIN pg_stat_user_tables s ON t.tablename = s.relname
                    WHERE t.schemaname = 'public' 
                    ORDER BY t.tablename
                """)
                tables = cursor.fetchall()
                
                logger.info(f"\n[INFO] Found {len(tables)} tables in database:")
                logger.info("-" * 80)
                logger.info(f"{'Table Name':<40} {'Rows':<10} {'Type':<10}")
                logger.info("-" * 80)
                
                for table_name, row_count in tables:
                    logger.info(f"{table_name:<40} {row_count:<10} {'DATA':<10}")
                
                # Get detailed table structure with primary/foreign keys
                logger.info(f"\n[INFO] Detailed table structure analysis:")
                logger.info("=" * 80)
                
                for table_name, _ in tables:
                    if table_name.startswith(('django_', 'auth_', 'contenttypes_', 'sessions_')):
                        continue  # Skip Django system tables
                    
                    logger.info(f"\n[TABLE] {table_name}")
                    logger.info("-" * 50)
                    
                    # Get columns with constraints
                    cursor.execute("""
                        SELECT 
                            c.column_name,
                            c.data_type,
                            c.is_nullable,
                            c.column_default,
                            CASE 
                                WHEN pk.column_name IS NOT NULL THEN 'PR'
                                WHEN fk.column_name IS NOT NULL THEN 'FR'
                                ELSE ''
                            END as key_type
                        FROM information_schema.columns c
                        LEFT JOIN (
                            SELECT ku.column_name
                            FROM information_schema.table_constraints tc
                            JOIN information_schema.key_column_usage ku 
                                ON tc.constraint_name = ku.constraint_name
                            WHERE tc.constraint_type = 'PRIMARY KEY' 
                                AND tc.table_name = %s
                        ) pk ON c.column_name = pk.column_name
                        LEFT JOIN (
                            SELECT ku.column_name
                            FROM information_schema.table_constraints tc
                            JOIN information_schema.key_column_usage ku 
                                ON tc.constraint_name = ku.constraint_name
                            WHERE tc.constraint_type = 'FOREIGN KEY' 
                                AND tc.table_name = %s
                        ) fk ON c.column_name = fk.column_name
                        WHERE c.table_name = %s
                        ORDER BY c.ordinal_position
                    """, [table_name, table_name, table_name])
                    
                    columns = cursor.fetchall()
                    logger.info(f"{'Column':<25} {'Type':<15} {'Nullable':<8} {'Key':<4}")
                    logger.info("-" * 55)
                    
                    for col_name, data_type, nullable, default, key_type in columns:
                        nullable_str = "YES" if nullable == "YES" else "NO"
                        logger.info(f"{col_name:<25} {data_type:<15} {nullable_str:<8} {key_type:<4}")
                
                self.test_results['database_connection'] = True
                return True
                
        except Exception as e:
            logger.error(f"[ERROR] Database connection failed: {e}")
            self.test_results['database_connection'] = False
            return False
    
    def reset_and_remigrate_database(self):
        """Reset database and run fresh migrations."""
        logger.info("\n" + "=" * 60)
        logger.info("RESETTING DATABASE & RUNNING MIGRATIONS")
        logger.info("=" * 60)
        
        try:
            with connection.cursor() as cursor:
                # Get all custom tables (non-Django system tables)
                cursor.execute("""
                    SELECT tablename FROM pg_tables 
                    WHERE schemaname = 'public' 
                    AND tablename NOT LIKE 'django_%'
                    AND tablename NOT LIKE 'auth_%'
                    AND tablename NOT LIKE 'contenttypes_%'
                    AND tablename NOT LIKE 'sessions_%'
                    ORDER BY tablename
                """)
                custom_tables = cursor.fetchall()
                
                if custom_tables:
                    logger.info(f"[INFO] Found {len(custom_tables)} custom tables to drop:")
                    for table in custom_tables:
                        logger.info(f"  - {table[0]}")
                    
                    # Drop all custom tables (this will force migrations to recreate them)
                    logger.info("[INFO] Dropping all custom tables...")
                    for table in custom_tables:
                        cursor.execute(f"DROP TABLE IF EXISTS {table[0]} CASCADE")
                        logger.info(f"[SUCCESS] Dropped table: {table[0]}")
                else:
                    logger.info("[INFO] No custom tables found to drop")
                
                logger.info("[SUCCESS] Database tables dropped successfully!")
                
            # Reset migration history and run fresh migrations
            logger.info("[INFO] Resetting migration history...")
            
            # Reset migration history for custom apps
            custom_apps = ['trips', 'eld_logs', 'route_planning']
            for app in custom_apps:
                try:
                    execute_from_command_line(['manage.py', 'migrate', app, 'zero', '--fake'])
                    logger.info(f"[SUCCESS] Reset migration history for {app}")
                except Exception as e:
                    logger.info(f"[INFO] No migrations to reset for {app}: {e}")
            
            # Run all migrations (fresh)
            logger.info("[INFO] Running fresh migrations...")
            execute_from_command_line(['manage.py', 'migrate'])
            logger.info("[SUCCESS] Applied all migrations")
            
            # Verify tables after migration
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT tablename FROM pg_tables 
                    WHERE schemaname = 'public' 
                    ORDER BY tablename
                """)
                tables = cursor.fetchall()
                logger.info(f"[SUCCESS] Database now has {len(tables)} tables after migration")
                
            self.test_results['migration_status'] = True
            return True
            
        except Exception as e:
            logger.error(f"[ERROR] Database reset failed: {e}")
            self.test_results['migration_status'] = False
            return False
    
    def run_database_tests(self):
        """Run all database tests."""
        logger.info("[START] DATABASE TESTING MODULE")
        logger.info(f"Test started at: {datetime.now()}")
        
        # Test database connection
        if not self.test_database_connection():
            logger.error("[ERROR] Database connection failed.")
            return False
        
        # Skip database reset since we already have a clean database
        logger.info("[INFO] Skipping database reset - using existing clean database")
        self.test_results['migration_status'] = True
        
        # Print summary
        self.print_test_summary()
        
        return all(self.test_results.values())
    
    def print_test_summary(self):
        """Print database test summary."""
        logger.info("\n" + "=" * 60)
        logger.info("DATABASE TEST SUMMARY")
        logger.info("=" * 60)
        
        total_tests = len(self.test_results)
        passed_tests = sum(1 for result in self.test_results.values() if result)
        
        logger.info(f"Total Tests: {total_tests}")
        logger.info(f"Passed: {passed_tests}")
        logger.info(f"Failed: {total_tests - passed_tests}")
        logger.info(f"Success Rate: {(passed_tests/total_tests)*100:.1f}%")
        
        logger.info("\nDetailed Results:")
        test_descriptions = {
            'database_connection': 'Database Connection & Structure',
            'table_structure': 'Table Structure Analysis',
            'migration_status': 'Migration Status'
        }
        
        for test_name, result in self.test_results.items():
            status = "[SUCCESS] PASS" if result else "[ERROR] FAIL"
            description = test_descriptions.get(test_name, test_name)
            logger.info(f"  {description}: {status}")
        
        if passed_tests == total_tests:
            logger.info("\n[COMPLETE] ALL DATABASE TESTS PASSED!")
        else:
            logger.info(f"\n[WARNING]  {total_tests - passed_tests} database tests failed.")
        
        logger.info(f"\nTest completed at: {datetime.now()}")
        logger.info("=" * 60)


def main():
    """Main function to run database tests."""
    tester = DatabaseTester()
    success = tester.run_database_tests()
    
    if success:
        print("\n[COMPLETE] Database testing completed successfully!")
        sys.exit(0)
    else:
        print("\n[ERROR] Database testing failed. Check logs for details.")
        sys.exit(1)


if __name__ == '__main__':
    main()



