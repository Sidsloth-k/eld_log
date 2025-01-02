# ELD Log Project

A comprehensive full-stack application for truck drivers to manage trips, generate ELD (Electronic Logging Device) logs, and plan routes while ensuring compliance with Hours of Service (HOS) regulations.

## Features

### Trip Management
- Create and manage truck trips with pickup and dropoff locations
- Track trip status (planned, in-progress, completed, cancelled)
- Calculate trip duration, distance, and efficiency metrics
- Plan fuel stops and rest stops along routes
- Generate multiple ELD log sheets for longer trips

### ELD Log Generation
- Generate compliant daily log sheets following FMCSA regulations
- Track duty status (Off Duty, Sleeper Berth, Driving, On Duty Not Driving)
- Calculate Hours of Service compliance (70-hour/8-day rule)
- Support for 34-hour restart provisions
- PDF generation for log sheets
- Violation detection and reporting

### Route Planning
- Interactive map integration with Google Maps/Mapbox
- Route optimization for time, distance, fuel efficiency, and HOS compliance
- Automatic fuel stop planning (every 1000 miles)
- Rest stop recommendations based on HOS regulations
- Geocoding and address validation
- Nearby places search (fuel stations, rest areas, restaurants)

### Hours of Service (HOS) Compliance
- Real-time HOS calculations
- Daily and weekly hour tracking
- Violation detection and alerts
- Driver availability calculations
- 34-hour restart eligibility checking

## Technology Stack

### Backend
- **Django 5.2.6** - Web framework
- **Django REST Framework** - API development
- **PostgreSQL/SQLite** - Database
- **ReportLab** - PDF generation
- **Requests** - External API integration

### Frontend (Planned)
- **React** - Frontend framework
- **Google Maps API/Mapbox** - Map integration
- **Material-UI** - UI components

## Project Structure

```
eld_log_project/
├── eld_log_project/          # Main project settings
│   ├── settings/             # Environment-specific settings
│   │   ├── base.py          # Base settings
│   │   ├── development.py   # Development settings
│   │   └── production.py    # Production settings
│   └── urls.py              # Main URL configuration
├── trips/                   # Trip management app
│   ├── models.py           # Trip, TripStop, RouteSegment models
│   ├── serializers.py      # API serializers
│   ├── views/              # API views
│   ├── services/           # Business logic
│   └── admin.py            # Admin configuration
├── eld_logs/               # ELD log generation app
│   ├── models.py           # ELDLog, DutyStatusEntry, HOS models
│   ├── serializers.py      # API serializers
│   ├── views/              # API views
│   ├── services/           # HOS calculation and PDF generation
│   └── admin.py            # Admin configuration
├── route_planning/         # Route planning app
│   ├── models.py           # RoutePlan, RestStop, FuelStop models
│   ├── serializers.py      # API serializers
│   ├── views/              # API views
│   ├── services/           # Map integration and optimization
│   └── admin.py            # Admin configuration
└── requirements.txt        # Python dependencies
```

## Installation

### Prerequisites
- Python 3.8+
- PostgreSQL (for production)
- Google Maps API key (optional)
- Mapbox API key (optional)

### Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd eld_log_project
   ```

2. **Create virtual environment**
   ```bash
   python -m venv eld_log_env
   source eld_log_env/bin/activate  # On Windows: eld_log_env\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment configuration**
   ```bash
   cp env.example .env
   # Edit .env with your configuration
   ```

5. **Database setup**
   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```

6. **Run development server**
   ```bash
   python manage.py runserver
   ```

## API Endpoints

### Trips
- `GET /api/trips/` - List all trips
- `POST /api/trips/` - Create new trip
- `GET /api/trips/{id}/` - Get trip details
- `PUT /api/trips/{id}/` - Update trip
- `DELETE /api/trips/{id}/` - Delete trip
- `GET /api/trips/{id}/calculations/` - Get trip calculations
- `GET /api/trips/search/` - Search trips
- `GET /api/trips/statistics/` - Get trip statistics

### ELD Logs
- `GET /api/eld-logs/` - List all ELD logs
- `POST /api/eld-logs/` - Create new ELD log
- `GET /api/eld-logs/{id}/` - Get ELD log details
- `GET /api/eld-logs/{id}/pdf/` - Generate PDF
- `POST /api/eld-logs/{id}/certify/` - Certify ELD log
- `GET /api/eld-logs/statistics/` - Get ELD log statistics

### Route Planning
- `GET /api/route-planning/` - List all route plans
- `POST /api/route-planning/` - Create new route plan
- `POST /api/route-planning/geocode/` - Geocode address
- `POST /api/route-planning/directions/` - Get route directions
- `GET /api/route-planning/nearby-places/` - Find nearby places
- `POST /api/route-planning/{id}/optimize/` - Optimize route

## Configuration

### Environment Variables

```env
# Django Settings
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database Settings
DB_NAME=eld_log_db
DB_USER=eld_log_user
DB_PASSWORD=your-db-password
DB_HOST=localhost
DB_PORT=5432

# Map API Settings
GOOGLE_MAPS_API_KEY=your-google-maps-api-key
MAPBOX_API_KEY=your-mapbox-api-key

# ELD Log Settings
ELD_MAX_DAILY_HOURS=11
ELD_MAX_WEEKLY_HOURS=70
ELD_MIN_REST_HOURS=10
ELD_FUEL_STOP_INTERVAL=1000
```

## Usage

### Creating a Trip

1. **Create a new trip**
   ```bash
   POST /api/trips/
   {
     "current_location": "123 Main St, City, State",
     "pickup_location": "456 Pickup Ave, City, State",
     "dropoff_location": "789 Delivery St, City, State",
     "current_cycle_hours": 25.5,
     "planned_start_time": "2024-01-15T08:00:00Z"
   }
   ```

2. **Get trip calculations**
   ```bash
   GET /api/trips/{trip_id}/calculations/
   ```

3. **Generate route plan**
   ```bash
   POST /api/route-planning/
   {
     "trip": trip_id,
     "avoid_tolls": false,
     "optimize_for_time": true
   }
   ```

### Generating ELD Logs

1. **Create ELD log for trip**
   ```bash
   POST /api/eld-logs/
   {
     "trip": trip_id,
     "log_date": "2024-01-15",
     "driver_name": "John Doe",
     "carrier_name": "ABC Trucking"
   }
   ```

2. **Add duty status entries**
   ```bash
   POST /api/eld-logs/{log_id}/entries/create/
   {
     "duty_status": "driving",
     "start_time": "2024-01-15T08:00:00Z",
     "end_time": "2024-01-15T12:00:00Z",
     "location": "Highway 95, Mile 150"
   }
   ```

3. **Generate PDF**
   ```bash
   GET /api/eld-logs/{log_id}/pdf/
   ```

## Testing

### Primary Test Suite - Comprehensive Backend Test

The **Comprehensive Backend Test** is the primary test that validates the entire ELD Log system. It performs:

- **Database Analysis**: Connection testing, table inspection with row counts, primary/foreign key identification
- **Database Reset**: Clears all data and runs fresh migrations
- **Complete Data Seeding**: Creates realistic test data for all ELD Log requirements
- **Model Testing**: Validates all models and relationships
- **Service Testing**: Tests HOS calculations, compliance checking, and business logic
- **API Testing**: Validates all POST operations and endpoints

```bash
# Run the PRIMARY comprehensive test
python tests/run_all_tests.py

# Or run the comprehensive test directly
python tests/test_backend_comprehensive.py
```

### Secondary Test Suites

```bash
# Run Django unit tests only
python manage.py test

# Run specific app tests
python manage.py test trips
python manage.py test eld_logs
python manage.py test route_planning

# Run database configuration tests
python tests/test_database_urls.py
python tests/test_db_config.py
python tests/database_examples.py

# Run with coverage
coverage run --source='.' manage.py test
coverage report
```

### Test Output

The comprehensive test provides detailed logging including:
- Database structure analysis with table schemas
- Row counts for each table
- Primary key (PR) and Foreign key (FR) identification
- Step-by-step data creation process
- Service method testing results
- Complete test summary with success rates

## Deployment

### Production Settings

1. **Set environment variables**
   ```bash
   export DJANGO_SETTINGS_MODULE=eld_log_project.settings.production
   ```

2. **Collect static files**
   ```bash
   python manage.py collectstatic
   ```

3. **Run migrations**
   ```bash
   python manage.py migrate
   ```

4. **Deploy to your preferred platform**
   - Heroku
   - AWS
   - DigitalOcean
   - Vercel (for frontend)

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Submit a pull request

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Support

For support and questions, please open an issue in the repository or contact the development team.
