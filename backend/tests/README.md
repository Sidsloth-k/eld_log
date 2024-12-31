# ELD Log Project - Test Suite

This directory contains all test files for the ELD Log Project, organized for easy maintenance and execution.

## Test Structure

### Django App Tests
Located in individual app directories:
- `trips/tests/` - Trip-related model and service tests
- `eld_logs/tests/` - ELD log model and service tests  
- `route_planning/tests/` - Route planning model tests

### Database Configuration Tests
Located in this directory:
- `test_database_urls.py` - Tests DATABASE_URL parsing for all database types
- `test_db_config.py` - Tests individual parameter database configuration
- `database_examples.py` - Examples of different database configurations
- `switch_database.py` - Database switching demonstration
- `run_all_tests.py` - Comprehensive test runner

## Running Tests

### Run All Tests
```bash
# From project root
python tests/run_all_tests.py

# Or activate virtual environment first
source eld_log_env/Scripts/activate
python tests/run_all_tests.py
```

### Run Django App Tests Only
```bash
# From project root
python manage.py test trips.tests.test_models trips.tests.test_services eld_logs.tests.test_models eld_logs.tests.test_services route_planning.tests.test_models --verbosity=1
```

### Run Individual Test Files
```bash
# Database URL tests
python tests/test_database_urls.py

# Database config tests
python tests/test_db_config.py

# Database examples
python tests/database_examples.py

# Database switching demo
python tests/switch_database.py
```

### Run Specific App Tests
```bash
# Trip tests only
python manage.py test trips.tests.test_models trips.tests.test_services

# ELD log tests only
python manage.py test eld_logs.tests.test_models eld_logs.tests.test_services

# Route planning tests only
python manage.py test route_planning.tests.test_models
```

## Test Coverage

### Django App Tests (45 tests total)
- **Trip Models**: 9 tests
- **ELD Log Models**: 9 tests  
- **Route Planning Models**: 9 tests
- **ELD Log Services**: 18 tests

### Database Configuration Tests
- **URL Parsing**: 8 different database URL formats
- **Individual Parameters**: 3 database types (SQLite, MySQL, PostgreSQL)
- **Priority Testing**: DATABASE_URL vs individual parameters
- **Connection Testing**: Database connectivity validation

## Test Categories

### Unit Tests
- Model creation and validation
- Service method functionality
- Database configuration parsing

### Integration Tests
- Database connection testing
- URL parsing and configuration
- Priority system validation

### Example/Demo Tests
- Database switching demonstrations
- Configuration examples for different deployment scenarios
- Real-world usage patterns

## Database Support

The test suite validates support for:
- **SQLite** (default, local development)
- **MySQL** (XAMPP, local and cloud)
- **PostgreSQL** (local, Supabase, Heroku, Railway)

## Environment Variables

Tests use environment variables for configuration:
- `DATABASE_URL` - Primary database configuration
- `DATABASE_TYPE` - Fallback database type
- Individual database parameters (MYSQL_*, POSTGRES_*)

## Continuous Integration

The test suite is designed to work with CI/CD pipelines:
- All tests can be run non-interactively
- Database configuration is environment-based
- No external dependencies required for basic tests

## Troubleshooting

### Common Issues

1. **Import Errors**: Ensure you're running from the project root directory
2. **Database Connection**: Check that your database service is running
3. **Environment Variables**: Verify your `.env` file is properly configured
4. **Virtual Environment**: Make sure the virtual environment is activated

### Debug Mode

Run tests with verbose output:
```bash
python manage.py test --verbosity=2
```

### Test Database

Django automatically creates and destroys test databases, so no manual setup is required.
