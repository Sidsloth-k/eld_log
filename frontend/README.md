# ELD Logs Management Frontend

A minimalist React frontend for the ELD (Electronic Logging Device) Logs Management System. This frontend provides a terminal-like interface for managing driver logs, generating PDF reports, and handling authentication.

## Features

- **Terminal-style Interface**: Clean, minimalist design inspired by command-line interfaces
- **User Authentication**: Login and registration with role-based access (Driver, Fleet Manager, Admin)
- **ELD Log Management**: Create, view, edit, and manage electronic logging device logs
- **Duty Status Entries**: Track driving, on-duty, off-duty, and sleeper berth time
- **PDF Generation**: Generate and download PDF reports with digital signatures
- **Real-time Data**: Live updates and statistics dashboard
- **Responsive Design**: Works on desktop and mobile devices

## Technology Stack

- **React 18**: Modern React with hooks
- **React Router**: Client-side routing
- **Axios**: HTTP client for API communication
- **CSS3**: Custom terminal-style styling
- **Date-fns**: Date manipulation utilities

## Installation

1. **Prerequisites**:
   - Node.js (v14 or higher)
   - npm or yarn
   - Backend API running on port 8000

2. **Install Dependencies**:
   ```bash
   cd frontend
   npm install
   ```

3. **Environment Setup**:
   Create a `.env` file in the frontend directory:
   ```env
   REACT_APP_API_URL=http://localhost:8000/api
   ```

4. **Start Development Server**:
   ```bash
   npm start
   ```

   The application will open at `http://localhost:3000`

## Project Structure

```
frontend/
├── public/
│   └── index.html          # HTML template
├── src/
│   ├── components/         # React components
│   │   ├── Login.js       # Authentication login
│   │   ├── Register.js    # User registration
│   │   ├── Dashboard.js   # Main dashboard
│   │   ├── ELDLogForm.js  # ELD log creation/editing
│   │   ├── ELDLogList.js  # ELD logs listing
│   │   ├── PDFViewer.js   # PDF management
│   │   └── Navigation.js  # Navigation component
│   ├── contexts/
│   │   └── AuthContext.js # Authentication context
│   ├── services/
│   │   └── api.js         # API service layer
│   ├── App.js             # Main application component
│   ├── App.css            # Application styles
│   ├── index.js           # Application entry point
│   └── index.css          # Global styles
├── package.json           # Dependencies and scripts
└── README.md             # This file
```

## Usage

### Authentication

1. **Register**: Create a new account with role selection
2. **Login**: Access the system with username/password
3. **Roles**:
   - **Driver**: Can create and manage their own ELD logs
   - **Fleet Manager**: Can view and manage all driver logs
   - **Admin**: Full system access

### ELD Log Management

1. **Create Log**: Navigate to "NEW LOG" to create a new ELD log
2. **Fill Details**: Enter driver, carrier, and vehicle information
3. **Add Duty Entries**: Track driving, on-duty, off-duty, and sleeper berth time
4. **Certify Log**: Mark logs as certified when complete
5. **Generate PDF**: Create PDF reports with digital signatures

### PDF Reports

1. **View PDFs**: Browse generated PDF files
2. **Download**: Save PDFs to your computer
3. **Preview**: View PDFs in the browser
4. **Digital Signatures**: All PDFs include compliance signatures

## API Integration

The frontend communicates with the Django REST API backend through:

- **Authentication**: JWT token-based authentication
- **ELD Logs**: CRUD operations for log management
- **PDF Generation**: Server-side PDF creation
- **Statistics**: Real-time dashboard data
- **File Management**: PDF upload/download

## Styling

The application uses a terminal-inspired design:

- **Color Scheme**: Green text on black background
- **Typography**: Courier New monospace font
- **Layout**: Command-line interface styling
- **Components**: Card-based layout with terminal prompts
- **Responsive**: Mobile-friendly design

## Development

### Available Scripts

- `npm start`: Start development server
- `npm build`: Build for production
- `npm test`: Run tests
- `npm eject`: Eject from Create React App

### Code Style

- **Components**: Functional components with hooks
- **State Management**: React Context for global state
- **API Calls**: Centralized in services/api.js
- **Styling**: CSS modules with terminal theme
- **Error Handling**: User-friendly error messages

## Deployment

1. **Build for Production**:
   ```bash
   npm run build
   ```

2. **Serve Static Files**: The `build` folder contains static files that can be served by any web server

3. **Environment Variables**: Ensure `REACT_APP_API_URL` points to your production API

## Browser Support

- Chrome (recommended)
- Firefox
- Safari
- Edge

## Troubleshooting

### Common Issues

1. **API Connection Failed**:
   - Check if backend is running on port 8000
   - Verify `REACT_APP_API_URL` in .env file

2. **Authentication Issues**:
   - Clear browser localStorage
   - Check token expiration

3. **PDF Generation Fails**:
   - Ensure backend PDF service is working
   - Check browser popup blockers

### Debug Mode

Enable debug logging by adding to your browser console:
```javascript
localStorage.setItem('debug', 'true');
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is part of the ELD Logs Management System. See the main project README for license information.

## Support

For issues and questions:
1. Check the troubleshooting section
2. Review the backend API documentation
3. Create an issue in the project repository



