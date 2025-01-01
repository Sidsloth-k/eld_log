# ELD Logs Management System

A comprehensive Electronic Logging Device (ELD) management system built with Django REST Framework backend and React frontend.

## 🚀 Features

- **Driver Management**: Complete driver registration and management
- **ELD Log Creation**: Create and manage electronic logs
- **Trip Management**: Track and manage trips
- **PDF Generation**: Generate signed PDF reports
- **Role-based Access**: Admin, Fleet Manager, and Driver roles
- **Real-time Updates**: Live data synchronization
- **Responsive Design**: Terminal-style interface

## 🏗️ Architecture

- **Backend**: Django REST Framework with PostgreSQL/MySQL/SQLite support
- **Frontend**: React with modern hooks and component architecture
- **Authentication**: JWT-based authentication
- **Database**: Multi-database support (SQLite, MySQL, PostgreSQL)
- **PDF Generation**: ReportLab for PDF creation

## 📁 Project Structure

```
eld-logs-management/
├── backend/                 # Django REST API
│   ├── eld_logs/           # Main ELD logs app
│   ├── trips/              # Trip management
│   ├── route_planning/     # Route planning features
│   └── eld_log_project/    # Django project settings
├── frontend/               # React application
│   ├── src/
│   │   ├── components/     # React components
│   │   ├── hooks/          # Custom React hooks
│   │   ├── services/       # API services
│   │   └── contexts/       # React contexts
│   └── public/             # Static assets
└── docs/                   # Documentation
```

## 🛠️ Setup Instructions

### Prerequisites

- Python 3.8+
- Node.js 16+
- npm or yarn
- PostgreSQL/MySQL (optional, SQLite works out of the box)

### Backend Setup

1. **Navigate to backend directory:**
   ```bash
   cd backend
   ```

2. **Create virtual environment:**
   ```bash
   python -m venv eld_log_env
   # On Windows
   eld_log_env\Scripts\activate
   # On macOS/Linux
   source eld_log_env/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Environment Configuration:**
   ```bash
   cp env.example .env
   # Edit .env with your configuration
   ```

5. **Database Setup:**
   ```bash
   python manage.py migrate
   python manage.py createsuperuser
   ```

6. **Run Development Server:**
   ```bash
   python manage.py runserver
   ```

### Frontend Setup

1. **Navigate to frontend directory:**
   ```bash
   cd frontend
   ```

2. **Install dependencies:**
   ```bash
   npm install
   ```

3. **Environment Configuration:**
   ```bash
   cp env.example .env
   # Edit .env with your API URL
   ```

4. **Run Development Server:**
   ```bash
   npm start
   ```

## 🔧 Configuration

### Environment Variables

#### Backend (.env)
```env
# Django Settings
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# Database (choose one)
DATABASE_TYPE=sqlite  # or mysql, postgresql
DATABASE_URL=sqlite:///db.sqlite3

# JWT Settings
JWT_SIGNING_KEY=your-jwt-signing-key-here

# CORS Settings
CORS_ALLOWED_ORIGINS=http://localhost:3000
```

#### Frontend (.env)
```env
REACT_APP_API_URL=http://localhost:8000/api
REACT_APP_DEBUG=false
```

### Database Configuration

The system supports multiple databases:

- **SQLite** (default): No additional setup required
- **MySQL**: Install MySQL and configure connection
- **PostgreSQL**: Install PostgreSQL and configure connection

## 🚀 Deployment

### Production Checklist

1. **Environment Variables:**
   - Set `DEBUG=False`
   - Use strong `SECRET_KEY`
   - Configure production database
   - Set up proper CORS origins

2. **Security:**
   - Use HTTPS in production
   - Set secure cookie settings
   - Configure proper CORS policies

3. **Database:**
   - Run migrations: `python manage.py migrate`
   - Create superuser: `python manage.py createsuperuser`

4. **Static Files:**
   ```bash
   python manage.py collectstatic
   ```

### Docker Deployment (Optional)

```bash
# Build and run with Docker Compose
docker-compose up -d
```

## 📚 API Documentation

### Authentication Endpoints
- `POST /api/auth/login/` - User login
- `POST /api/auth/register/` - User registration
- `POST /api/auth/refresh/` - Refresh JWT token

### ELD Logs Endpoints
- `GET /api/eld-logs/` - List ELD logs
- `POST /api/eld-logs/` - Create ELD log
- `GET /api/eld-logs/{id}/` - Get ELD log details
- `PUT /api/eld-logs/{id}/` - Update ELD log
- `DELETE /api/eld-logs/{id}/` - Delete ELD log

### Trip Management
- `GET /api/trips/` - List trips
- `POST /api/trips/` - Create trip
- `GET /api/trips/{id}/` - Get trip details

## 🧪 Testing

### Backend Tests
```bash
cd backend
python manage.py test
```

### Frontend Tests
```bash
cd frontend
npm test
```

## 🔒 Security Features

- JWT-based authentication
- Role-based access control
- CORS protection
- CSRF protection
- Input validation
- SQL injection prevention

## 📝 User Roles

- **Admin**: Full system access
- **Fleet Manager**: Driver and log management
- **Driver**: Personal log creation and viewing

## 🐛 Troubleshooting

### Common Issues

1. **Database Connection Error:**
   - Check database credentials in `.env`
   - Ensure database server is running
   - Verify database exists

2. **CORS Error:**
   - Check `CORS_ALLOWED_ORIGINS` in backend settings
   - Verify frontend URL matches allowed origins

3. **Authentication Issues:**
   - Check JWT settings
   - Verify token expiration
   - Clear browser storage

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new features
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 📞 Support

For support and questions:
- Create an issue in the repository
- Contact the development team

## 🔄 Version History

- **v1.0.0** - Initial release with core ELD functionality
- **v1.1.0** - Added PDF generation and trip management
- **v1.2.0** - Refactored frontend components for better maintainability

---

**Note**: This is a development version. For production use, ensure all security measures are properly configured.
