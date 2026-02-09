# Workshop Flutter App - Setup Guide

## Prerequisites
1. Install Flutter SDK: https://docs.flutter.dev/get-started/install
2. Verify installation: `flutter doctor`

## Setup Steps

### 1. Create a new Flutter project
```bash
flutter create workshop_app
```

### 2. Copy the files
Copy the contents of this `flutter_app/` folder into your newly created Flutter project:
- Replace `lib/` folder entirely
- Replace `pubspec.yaml`
- Replace `analysis_options.yaml`

### 3. Update the API URL
Open `lib/services/api_service.dart` and change the `baseUrl` to your backend URL:
```dart
static const String baseUrl = 'https://YOUR-BACKEND-URL-HERE';
```

If running the backend locally, use:
```dart
static const String baseUrl = 'http://localhost:5000';
```

For Android emulator connecting to local backend:
```dart
static const String baseUrl = 'http://10.0.2.2:5000';
```

### 4. Install dependencies
```bash
cd workshop_app
flutter pub get
```

### 5. Run the app
```bash
# For Android
flutter run

# For iOS
flutter run -d ios

# For Web
flutter run -d chrome

# For Windows/Mac/Linux desktop
flutter run -d windows
flutter run -d macos
flutter run -d linux
```

## Features
- Login & Registration with role selection (Student/Teacher)
- Classroom management (create, join with codes, view members)
- Assignments (create, submit, grade with feedback)
- Video meetings via Jitsi (schedule or instant)
- Notifications system
- Dark/Light theme toggle
- Admin dashboard (for admin users)

## Project Structure
```
lib/
├── main.dart                    # App entry point
├── models/
│   ├── user.dart               # User model
│   └── classroom.dart          # Classroom, Assignment, Meeting models
├── services/
│   ├── api_service.dart        # HTTP client for Flask backend
│   └── auth_service.dart       # Authentication state management
├── screens/
│   ├── auth/
│   │   ├── login_screen.dart
│   │   └── register_screen.dart
│   ├── classroom/
│   │   ├── classrooms_screen.dart
│   │   └── classroom_detail_screen.dart
│   ├── assignment/
│   │   ├── assignments_screen.dart
│   │   └── assignment_detail_screen.dart
│   ├── meeting/
│   │   ├── meetings_screen.dart
│   │   └── meetings_overview_screen.dart
│   ├── admin/
│   │   └── admin_screen.dart
│   ├── home_screen.dart
│   ├── notifications_screen.dart
│   └── settings_screen.dart
└── widgets/
    └── loading_overlay.dart
```

## Optional: Custom Font
To use Poppins font, download it from Google Fonts and add to `assets/fonts/`:
1. Download from https://fonts.google.com/specimen/Poppins
2. Create `assets/fonts/` directory
3. Add font files and uncomment the fonts section in `pubspec.yaml`

## Backend
The Flask backend is hosted separately. Make sure the backend is running and accessible before using the Flutter app.
