#!/usr/bin/env python
"""
ELD Log Project - Live Server Runner
Runs the Django development server with optional comprehensive testing.
"""
import os
import sys
import subprocess
from pathlib import Path

# Add the backend directory to Python path
BASE_DIR = Path(__file__).resolve().parent
sys.path.append(str(BASE_DIR))

def load_env_variables():
    """Load environment variables from .env file."""
    try:
        from dotenv import load_dotenv
        load_dotenv()
        return True
    except ImportError:
        print("[WARNING] python-dotenv not installed. Using system environment variables only.")
        return False

def get_server_config():
    """Get server configuration from environment variables."""
    host = os.getenv('SERVER_HOST', '127.0.0.1')
    port = os.getenv('SERVER_PORT', '8000')
    debug = os.getenv('DEBUG', 'True').lower() == 'true'
    
    return {
        'host': host,
        'port': port,
        'debug': debug
    }

def ask_user_choice():
    """Ask user if they want to run comprehensive tests."""
    print("\n" + "=" * 80)
    print("ELD LOG PROJECT - LIVE SERVER")
    print("=" * 80)
    print("This will start the Django development server for the ELD Log system.")
    print("\nOptions:")
    print("1. Run comprehensive tests first, then start server")
    print("2. Skip tests and start server directly")
    print("3. Exit")
    print("\n" + "=" * 80)
    
    while True:
        try:
            choice = input("\nEnter your choice (1/2/3): ").strip()
            if choice in ['1', '2', '3']:
                return choice
            else:
                print("❌ Please enter 1, 2, or 3")
        except KeyboardInterrupt:
            print("\n\n👋 Exiting...")
            sys.exit(0)

def run_comprehensive_tests():
    """Run the comprehensive backend tests."""
    print("\n" + "=" * 80)
    print("RUNNING COMPREHENSIVE BACKEND TESTS")
    print("=" * 80)
    
    try:
        # Set Django settings
        os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'eld_log_project.settings.development')
        
        # Run the comprehensive test
        result = subprocess.run([
            sys.executable, 
            str(BASE_DIR / 'tests' / 'test_backend_comprehensive.py')
        ], cwd=BASE_DIR)
        
        if result.returncode == 0:
            print("\n✅ Comprehensive tests PASSED! Starting server...")
            return True
        else:
            print("\n❌ Comprehensive tests FAILED!")
            choice = input("Do you want to start the server anyway? (y/n): ").strip().lower()
            return choice in ['y', 'yes']
            
    except Exception as e:
        print(f"\n❌ Error running tests: {e}")
        choice = input("Do you want to start the server anyway? (y/n): ").strip().lower()
        return choice in ['y', 'yes']

def start_django_server(config):
    """Start the Django development server."""
    print("\n" + "=" * 80)
    print("STARTING DJANGO DEVELOPMENT SERVER")
    print("=" * 80)
    
    # Set Django settings
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'eld_log_project.settings.development')
    
    # Build server command
    cmd = [
        sys.executable, 'manage.py', 'runserver',
        f"{config['host']}:{config['port']}"
    ]
    
    print(f"🚀 Server Configuration:")
    print(f"  🌐 Host: {config['host']}")
    print(f"  🔌 Port: {config['port']}")
    print(f"  🐛 Debug: {config['debug']}")
    print(f"  🔗 URL: http://{config['host']}:{config['port']}")
    
    if config['host'] in ['0.0.0.0', '127.0.0.1']:
        print(f"  🏠 Local URL: http://localhost:{config['port']}")
    
    print("\n" + "=" * 80)
    print("🚀 SERVER STARTING...")
    print("=" * 80)
    print("📱 Homepage: http://localhost:8000/")
    print("🔗 API Root: http://localhost:8000/api/")
    print("❤️  Health Check: http://localhost:8000/api/health/")
    print("⚙️  Admin Panel: http://localhost:8000/admin/")
    print("\nPress Ctrl+C to stop the server")
    print("=" * 80)
    
    try:
        # Start the server
        subprocess.run(cmd, cwd=BASE_DIR)
    except KeyboardInterrupt:
        print("\n\n🛑 Server stopped by user")
    except Exception as e:
        print(f"\n❌ Error starting server: {e}")
        sys.exit(1)

def check_requirements():
    """Check if all requirements are installed."""
    print("Checking requirements...")
    
    try:
        import django
        print(f"✅ Django {django.get_version()}")
    except ImportError:
        print("❌ Django not installed")
        return False
    
    try:
        import psycopg2
        print("✅ PostgreSQL adapter installed")
    except ImportError:
        print("⚠️  PostgreSQL adapter not installed (using SQLite)")
    
    try:
        import pymysql
        print("✅ MySQL adapter installed")
    except ImportError:
        print("⚠️  MySQL adapter not installed")
    
    return True

def main():
    """Main function to run the live server."""
    print("ELD LOG PROJECT - LIVE SERVER RUNNER")
    print("=" * 80)
    
    # Load environment variables
    load_env_variables()
    
    # Check requirements
    if not check_requirements():
        print("\n❌ Missing requirements. Please install them first.")
        sys.exit(1)
    
    # Get server configuration
    config = get_server_config()
    
    # Ask user choice
    choice = ask_user_choice()
    
    if choice == '3':
        print("Exiting...")
        sys.exit(0)
    
    # Run tests if requested
    if choice == '1':
        if not run_comprehensive_tests():
            print("Server startup cancelled due to test failures.")
            sys.exit(1)
    
    # Start the server
    start_django_server(config)

if __name__ == '__main__':
    main()
