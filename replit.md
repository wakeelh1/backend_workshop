# Workshop Classroom & Meetings App

## Overview
A comprehensive educational platform combining classroom management with video meeting capabilities. Built with Flask backend and modern web frontend (Progressive Web App).

## Technology Stack
- **Backend**: Flask REST API with SQLAlchemy ORM
- **Database**: PostgreSQL (Replit built-in)
- **Authentication**: JWT-based authentication
- **Video Meetings**: Jitsi Meet integration
- **Frontend**: Vanilla JavaScript SPA with modern CSS

## Project Structure
```
backend/
├── app.py              # Main Flask application
├── models/
│   └── __init__.py     # SQLAlchemy models (User, Classroom, Assignment, etc.)
├── routes/
│   ├── auth.py         # Authentication endpoints
│   ├── classrooms.py   # Classroom management
│   ├── assignments.py  # Assignment & submission handling
│   ├── meetings.py     # Meeting scheduling & Jitsi integration
│   ├── admin.py        # Admin dashboard & analytics
│   └── notifications.py# Notification system
├── static/
│   ├── css/style.css   # Application styles
│   └── js/
│       ├── api.js      # API client
│       └── app.js      # Frontend application logic
└── templates/
    └── index.html      # Main HTML template
```

## Features
- **User Roles**: Student, Teacher, Admin
- **Classrooms**: Create, join with codes, manage members
- **Assignments**: Create, submit, grade with feedback
- **Meetings**: Schedule or instant meetings via Jitsi
- **Notifications**: In-app notification system
- **Admin Dashboard**: User management, analytics

## API Endpoints
- `/api/auth/*` - Authentication (register, login, profile)
- `/api/classrooms/*` - Classroom CRUD operations
- `/api/assignments/*` - Assignment management
- `/api/meetings/*` - Meeting scheduling
- `/api/notifications/*` - Notification handling
- `/api/admin/*` - Admin operations

## Running the App
The app runs on port 5000 with the Flask development server.

## Recent Changes
- Initial implementation (Feb 2026)
- Using PostgreSQL instead of Firebase (Supabase alternative)
- JWT authentication instead of Firebase Auth
- Jitsi Meet for video conferencing
