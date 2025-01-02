# ELD Logs Frontend Setup Guide

This guide will help you set up and run the React frontend for the ELD Logs Management System.

## Prerequisites

Before starting, ensure you have:

1. **Node.js** (v14 or higher) - [Download here](https://nodejs.org/)
2. **Backend API** running on port 8000
3. **Git** (for cloning the repository)

## Quick Start

### 1. Navigate to Frontend Directory
```bash
cd frontend
```

### 2. Install Dependencies
```bash
npm install
```

### 3. Configure Environment
```bash
# Copy the example environment file
cp env.example .env

# Edit the .env file if needed (default should work)
# REACT_APP_API_URL=http://localhost:8000/api
```

### 4. Start the Development Server
```bash
# Option 1: Use the startup script (recommended)
./start.sh

# Option 2: Use npm directly
npm start
```

The frontend will be available at: **http://localhost:3000**

## Features Overview

### 🖥️ Terminal-Style Interface
- Clean, minimalist design inspired by command-line interfaces
- Green text on black background
- Monospace font for authentic terminal feel

### 🔐 Authentication System
- **User Registration**: Create accounts with role selection
- **Login/Logout**: Secure authentication with JWT tokens
- **Role-Based Access**: Driver, Fleet Manager, Admin roles

### 📋 ELD Log Management
- **Create Logs**: Comprehensive form for ELD log creation
- **Edit Logs**: Modify existing logs and duty entries
- **View Logs**: List and filter all ELD logs
- **Certify Logs**: Mark logs as certified when complete

### 📊 Dashboard
- **Statistics**: Real-time system statistics
- **Recent Logs**: Quick access to recent activity
- **Quick Actions**: Fast navigation to common tasks

### 📄 PDF Generation
- **Generate PDFs**: Create PDF reports from ELD logs
- **View PDFs**: In-browser PDF viewer
- **Download PDFs**: Save reports to your computer
- **Digital Signatures**: Compliance-ready PDFs

## User Roles

### Driver
- Create and manage their own ELD logs
- View their driving history
- Generate PDF reports
- Track duty status entries

### Fleet Manager
- View all driver logs
- Manage driver assignments
- Access fleet-wide statistics
- Generate comprehensive reports

### Administrator
- Full system access
- User management
- System configuration
- Advanced reporting

## Navigation

The interface uses a simple navigation system:

- **DASHBOARD**: Main overview and statistics
- **ELD LOGS**: View and manage all logs
- **NEW LOG**: Create a new ELD log
- **PDF REPORTS**: Manage generated PDFs
- **FLEET MANAGER**: (Fleet Manager role only)

## API Integration

The frontend communicates with the Django backend through:

- **Authentication**: JWT token-based auth
- **ELD Logs**: Full CRUD operations
- **PDF Generation**: Server-side PDF creation
- **Statistics**: Real-time data updates
- **File Management**: PDF upload/download

## Troubleshooting

### Common Issues

#### 1. Backend Connection Failed
```
ERROR: Failed to load dashboard data
```
**Solution**: Ensure the backend is running on port 8000
```bash
cd backend
python manage.py runserver
```

#### 2. Authentication Issues
```
ERROR: Invalid credentials
```
**Solution**: 
- Check username/password
- Clear browser localStorage
- Try registering a new account

#### 3. PDF Generation Fails
```
ERROR: Failed to generate PDF
```
**Solution**:
- Check backend PDF service
- Ensure popup blockers are disabled
- Verify file permissions

#### 4. Dependencies Issues
```
ERROR: Module not found
```
**Solution**:
```bash
rm -rf node_modules package-lock.json
npm install
```

### Debug Mode

Enable detailed logging:
1. Open browser developer tools (F12)
2. Go to Console tab
3. Run: `localStorage.setItem('debug', 'true')`
4. Refresh the page

### Browser Compatibility

- **Chrome**: Recommended (best performance)
- **Firefox**: Good support
- **Safari**: Good support
- **Edge**: Good support

## Development

### Project Structure
```
frontend/
├── public/           # Static files
├── src/
│   ├── components/   # React components
│   ├── contexts/     # React contexts
│   ├── services/     # API services
│   └── styles/       # CSS files
├── package.json      # Dependencies
└── README.md         # Documentation
```

### Available Scripts
- `npm start`: Development server
- `npm build`: Production build
- `npm test`: Run tests
- `npm eject`: Eject from Create React App

### Code Style
- Functional components with hooks
- Context for global state
- Centralized API calls
- Terminal-inspired styling

## Production Deployment

### 1. Build for Production
```bash
npm run build
```

### 2. Serve Static Files
The `build` folder contains static files that can be served by:
- Apache
- Nginx
- Node.js server
- CDN services

### 3. Environment Configuration
Set production environment variables:
```env
REACT_APP_API_URL=https://your-api-domain.com/api
```

## Security Notes

- JWT tokens are stored in localStorage
- All API calls include authentication headers
- CORS is configured for localhost development
- HTTPS recommended for production

## Support

For issues and questions:

1. Check this troubleshooting guide
2. Review the backend API documentation
3. Check browser console for errors
4. Create an issue in the project repository

## Next Steps

After setting up the frontend:

1. **Test Authentication**: Register and login
2. **Create ELD Logs**: Test the log creation process
3. **Generate PDFs**: Test PDF generation and download
4. **Explore Features**: Try all available features
5. **Customize**: Modify styling or add features as needed

The frontend is designed to be simple, fast, and easy to use while providing all the essential functionality for ELD log management.



