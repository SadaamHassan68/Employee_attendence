# 🎯 Face Recognition Employee Attendance System

A modern, AI-powered employee attendance tracking system using facial recognition technology. Built with Flask, OpenCV, and face_recognition library.

![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-3.0.0-green.svg)
![OpenCV](https://img.shields.io/badge/OpenCV-4.8.1-red.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## ✨ Features

### 🔐 AI-Powered Face Recognition
- Advanced facial recognition using dlib and face_recognition
- Multiple face samples per employee for better accuracy
- Real-time face detection and matching
- Confidence scoring for each recognition

### ⏰ Automated Attendance Tracking
- **Check-In/Check-Out**: Automatic detection of entry and exit
- **Late Detection**: Automatic marking based on office hours (default: 9:00 AM)
- **Status Tracking**: On-time, Late, or Absent status
- **Real-time Processing**: Instant attendance marking

### 📊 Admin Dashboard
- Total employee count
- Today's attendance statistics
- Recent attendance records
- Employee management (CRUD operations)
- Comprehensive attendance reports

### 🎨 Modern UI/UX
- Glassmorphism design with vibrant gradients
- Smooth animations and transitions
- Fully responsive (mobile, tablet, desktop)
- Dark theme with modern aesthetics
- Bootstrap 5 framework

## 🛠️ Technology Stack

### Backend
- **Flask** - Web framework
- **SQLAlchemy** - ORM for database management
- **SQLite** - Database (easily switchable to MySQL)
- **Werkzeug** - Password hashing and security

### Face Recognition
- **OpenCV** - Computer vision and image processing
- **face_recognition** - Face detection and encoding (powered by dlib)
- **NumPy** - Numerical operations
- **Pillow** - Image handling

### Frontend
- **HTML5/CSS3** - Structure and styling
- **JavaScript (ES6+)** - Interactive functionality
- **Bootstrap 5** - Responsive framework
- **Bootstrap Icons** - Icon library
- **Google Fonts (Inter)** - Modern typography

## 📋 Prerequisites

- Python 3.8 or higher
- Webcam (built-in or external)
- Windows/Linux/macOS
- pip (Python package manager)

## 🚀 Installation

### 1. Clone or Download the Project

```bash
cd "c:\Users\HP\OneDrive\Desktop\Emp Att"
```

### 2. Create Virtual Environment (Recommended)

```bash
python -m venv venv

# Activate on Windows
venv\Scripts\activate

# Activate on Linux/Mac
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

**Note**: Installing `dlib` may require additional setup:
- **Windows**: Install Visual Studio Build Tools or use pre-built wheels
- **Linux**: `sudo apt-get install cmake`
- **macOS**: `brew install cmake`

If you encounter issues with dlib, try:
```bash
pip install dlib-binary
```

### 4. Run the Application

```bash
python app.py
```

The application will:
- Create the database automatically
- Set up a default admin account
- Start the server on `http://localhost:5000`

### 5. Access the Application

Open your browser and navigate to:
```
http://localhost:5000
```

## 👤 Default Admin Credentials

```
Email: admin@system.com
Password: admin123
```

**⚠️ Important**: Change these credentials in production!

## 📖 User Guide

### For Employees

#### 1. Register as New Employee
1. Click **"Register Employee"** on the homepage
2. Fill in your details:
   - Full Name
   - Email Address
   - Department
   - Password
3. Click **"Register & Capture Face"**
4. You'll be redirected to the face capture page

#### 2. Capture Face Images
1. Allow camera access when prompted
2. Position your face in the center
3. Ensure good lighting
4. Click **"Capture Face"** 5 times
5. Each capture should be from slightly different angles
6. Click **"Complete Registration"** when done

#### 3. Mark Attendance
1. Go to **"Mark Attendance"** page
2. Allow camera access
3. Position your face in front of the camera
4. Click **"Mark Attendance"**
5. System will:
   - **First time today**: Check you in (On-time or Late)
   - **Second time**: Check you out

### For Administrators

#### 1. Login to Admin Panel
1. Click **"Admin Login"**
2. Enter credentials
3. Access the dashboard

#### 2. View Dashboard
- See total employees
- Check today's attendance statistics
- View recent attendance records

#### 3. Manage Employees
1. Go to **"Employees"** section
2. View all registered employees
3. See face sample counts
4. Delete employees if needed

#### 4. Generate Reports
1. Go to **"Reports"** section
2. Select date range
3. Click **"Filter"**
4. View detailed attendance records with:
   - Check-in/Check-out times
   - Hours worked
   - Status (On-time/Late/Absent)

## 🗄️ Database Schema

### Employees Table
| Column | Type | Description |
|--------|------|-------------|
| id | Integer | Primary key |
| name | String(100) | Employee name |
| email | String(120) | Unique email |
| department | String(50) | Department name |
| password_hash | String(255) | Hashed password |
| face_id | String(50) | Unique face ID |
| created_at | DateTime | Registration date |
| is_active | Boolean | Active status |

### Face_Data Table
| Column | Type | Description |
|--------|------|-------------|
| id | Integer | Primary key |
| employee_id | Integer | Foreign key to employees |
| face_encoding | LargeBinary | Pickled numpy array |
| image_path | String(255) | Path to face image |
| created_at | DateTime | Capture date |

### Attendance Table
| Column | Type | Description |
|--------|------|-------------|
| id | Integer | Primary key |
| employee_id | Integer | Foreign key to employees |
| date | Date | Attendance date |
| check_in | Time | Check-in time |
| check_out | Time | Check-out time |
| status | String(20) | On-time/Late/Absent |
| created_at | DateTime | Record creation |
| updated_at | DateTime | Last update |

### Admins Table
| Column | Type | Description |
|--------|------|-------------|
| id | Integer | Primary key |
| email | String(120) | Unique email |
| password_hash | String(255) | Hashed password |
| name | String(100) | Admin name |
| created_at | DateTime | Creation date |

## ⚙️ Configuration

Edit `config.py` to customize:

```python
# Office hours
OFFICE_START_TIME = time(9, 0)    # 9:00 AM
OFFICE_END_TIME = time(17, 0)     # 5:00 PM

# Face recognition settings
FACE_RECOGNITION_TOLERANCE = 0.6  # Lower = more strict
FACE_SAMPLES_PER_EMPLOYEE = 5     # Number of face images

# Camera settings
CAMERA_INDEX = 0  # 0 for laptop webcam, 1 for external
```

## 🔧 Troubleshooting

### Camera Not Working
- **Check permissions**: Ensure browser has camera access
- **Try different camera**: Change `CAMERA_INDEX` in config.py
- **Close other apps**: Close apps using the camera

### Face Not Detected
- **Improve lighting**: Ensure face is well-lit
- **Remove obstructions**: Remove glasses, masks, or hats
- **Adjust distance**: Move closer or farther from camera
- **Check camera quality**: Ensure camera is at least 720p

### Installation Issues with dlib
```bash
# Windows: Use pre-built wheel
pip install https://github.com/jloh02/dlib/releases/download/v19.22/dlib-19.22.99-cp38-cp38-win_amd64.whl

# Or use dlib-binary
pip install dlib-binary
```

### Database Errors
```bash
# Delete and recreate database
rm database/attendance.db
python app.py
```

## 🎓 Thesis/Project Suggestions

### Possible Thesis Titles
1. "Face Recognition-Based Employee Attendance System Using Deep Learning"
2. "Automated Attendance Management System with Facial Recognition Technology"
3. "AI-Powered Smart Attendance Tracking System for Organizations"
4. "Real-Time Face Recognition System for Employee Attendance Monitoring"

### Key Features to Highlight
- ✅ AI/Machine Learning implementation
- ✅ Real-world application
- ✅ Computer vision technology
- ✅ Automated workflow
- ✅ Security and accuracy
- ✅ Modern web technologies

### Potential Improvements
- Add anti-spoofing (liveness detection)
- Implement email notifications
- Add mobile app support
- Export reports to PDF/Excel
- Multi-location support
- Facial mask detection
- Integration with payroll systems

## 📁 Project Structure

```
Emp Att/
├── app.py                      # Main Flask application
├── config.py                   # Configuration settings
├── models.py                   # Database models
├── face_utils.py               # Face recognition utilities
├── requirements.txt            # Python dependencies
├── README.md                   # This file
│
├── static/
│   ├── css/
│   │   └── style.css          # Custom styles
│   ├── js/
│   │   └── main.js            # JavaScript utilities
│   └── faces/                 # Stored face images
│
├── templates/
│   ├── base.html              # Base template
│   ├── index.html             # Landing page
│   ├── admin/
│   │   ├── login.html         # Admin login
│   │   ├── dashboard.html     # Admin dashboard
│   │   ├── employees.html     # Employee management
│   │   └── reports.html       # Attendance reports
│   ├── employee/
│   │   ├── register.html      # Employee registration
│   │   └── capture_face.html  # Face capture
│   └── attendance/
│       └── mark.html          # Attendance marking
│
└── database/
    └── attendance.db          # SQLite database
```

## 🔒 Security Features

- ✅ Password hashing using Werkzeug
- ✅ Session management
- ✅ SQL injection protection (SQLAlchemy ORM)
- ✅ CSRF protection ready
- ✅ Secure face encoding storage

## 🌐 Browser Compatibility

- ✅ Chrome/Edge (Recommended)
- ✅ Firefox
- ✅ Safari
- ⚠️ Requires HTTPS for camera access (except localhost)

## 📝 License

This project is open-source and available under the MIT License.

## 👨‍💻 Author

Created for university thesis/project demonstration.

## 🙏 Acknowledgments

- **face_recognition** library by Adam Geitgey
- **dlib** by Davis King
- **Flask** framework
- **Bootstrap** team
- **OpenCV** community

## 📞 Support

For issues or questions:
1. Check the troubleshooting section
2. Review the user guide
3. Ensure all dependencies are installed correctly

---

**⭐ If you find this project useful, please consider giving it a star!**

**Made with ❤️ using Flask, OpenCV, and AI**
