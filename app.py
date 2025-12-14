from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
from models import db, Employee, FaceData, Attendance, Admin
from face_utils import FaceRecognitionSystem
from config import Config
from datetime import datetime, date, time
from functools import wraps
import os

app = Flask(__name__)
app.config.from_object(Config)

# Initialize database
db.init_app(app)

# Initialize face recognition system
face_system = FaceRecognitionSystem()

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Ensure database directory exists (for SQLite)
os.makedirs(os.path.join(Config.BASE_DIR, 'database'), exist_ok=True)


def login_required(f):
    """Decorator to require admin login"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'admin_id' not in session:
            flash('Please log in to access this page.', 'warning')
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated_function


@app.route('/')
def index():
    """Landing page"""
    return render_template('index.html')


# ==================== ADMIN ROUTES ====================

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    """Admin login page"""
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        admin = Admin.query.filter_by(email=email).first()
        
        if admin and admin.check_password(password):
            session['admin_id'] = admin.id
            session['admin_email'] = admin.email
            flash('Login successful!', 'success')
            return redirect(url_for('admin_dashboard'))
        else:
            flash('Invalid email or password.', 'danger')
    
    return render_template('admin/login.html')


@app.route('/admin/logout')
def admin_logout():
    """Admin logout"""
    session.clear()
    flash('Logged out successfully.', 'info')
    return redirect(url_for('index'))


@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    """Admin dashboard with statistics"""
    total_employees = Employee.query.filter_by(is_active=True).count()
    
    # Today's attendance
    today = date.today()
    today_attendance = Attendance.query.filter_by(date=today).all()
    present_count = len([a for a in today_attendance if a.status in ['On-time', 'Late']])
    late_count = len([a for a in today_attendance if a.status == 'Late'])
    
    # Recent attendance records
    recent_attendance = Attendance.query.order_by(Attendance.created_at.desc()).limit(10).all()
    
    return render_template('admin/dashboard.html',
                         total_employees=total_employees,
                         present_count=present_count,
                         late_count=late_count,
                         recent_attendance=recent_attendance)


@app.route('/admin/employees')
@login_required
def admin_employees():
    """Employee management page"""
    employees = Employee.query.order_by(Employee.created_at.desc()).all()
    return render_template('admin/employees.html', employees=employees)


@app.route('/admin/employee/delete/<int:employee_id>', methods=['POST'])
@login_required
def delete_employee(employee_id):
    """Delete employee"""
    employee = Employee.query.get_or_404(employee_id)
    
    # Delete associated face images
    for face_data in employee.face_data:
        if face_data.image_path and os.path.exists(face_data.image_path):
            os.remove(face_data.image_path)
    
    db.session.delete(employee)
    db.session.commit()
    
    flash(f'Employee {employee.name} deleted successfully.', 'success')
    return redirect(url_for('admin_employees'))


@app.route('/admin/reports')
@login_required
def admin_reports():
    """Attendance reports page"""
    # Get date range from query params
    start_date = request.args.get('start_date', date.today().strftime('%Y-%m-%d'))
    end_date = request.args.get('end_date', date.today().strftime('%Y-%m-%d'))
    
    # Query attendance records
    attendance_records = Attendance.query.filter(
        Attendance.date.between(start_date, end_date)
    ).order_by(Attendance.date.desc()).all()
    
    return render_template('admin/reports.html',
                         attendance_records=attendance_records,
                         start_date=start_date,
                         end_date=end_date)


# ==================== EMPLOYEE ROUTES ====================

@app.route('/register', methods=['GET', 'POST'])
def employee_register():
    """Employee registration page"""
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        department = request.form.get('department')
        password = request.form.get('password')
        
        # Check if email already exists
        if Employee.query.filter_by(email=email).first():
            flash('Email already registered.', 'danger')
            return redirect(url_for('employee_register'))
        
        # Create employee
        employee = Employee(
            name=name,
            email=email,
            department=department,
            face_id=f"EMP{datetime.now().strftime('%Y%m%d%H%M%S')}"
        )
        employee.set_password(password)
        
        db.session.add(employee)
        db.session.commit()
        
        flash(f'Employee registered successfully! Face ID: {employee.face_id}', 'success')
        return redirect(url_for('capture_face', employee_id=employee.id))
    
    return render_template('employee/register.html')


@app.route('/capture-face/<int:employee_id>')
def capture_face(employee_id):
    """Face capture page for employee"""
    employee = Employee.query.get_or_404(employee_id)
    return render_template('employee/capture_face.html', employee=employee)


@app.route('/api/save-face-data', methods=['POST'])
def save_face_data():
    """API endpoint to save face data"""
    try:
        employee_id = request.form.get('employee_id')
        image_file = request.files.get('image')
        
        if not image_file:
            return jsonify({'success': False, 'message': 'No image provided'})
        
        employee = Employee.query.get(employee_id)
        if not employee:
            return jsonify({'success': False, 'message': 'Employee not found'})
        
        # Save image
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
        filename = f"{employee.face_id}_{timestamp}.jpg"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        image_file.save(filepath)
        
        # Generate face encoding
        encoding = face_system.generate_face_encoding(filepath)
        
        if encoding is not None:
            # Save to database
            face_data = FaceData(
                employee_id=employee.id,
                image_path=filepath
            )
            face_data.set_encoding(encoding)
            db.session.add(face_data)
            db.session.commit()
            
            # Check how many samples we have
            sample_count = FaceData.query.filter_by(employee_id=employee.id).count()
            
            return jsonify({
                'success': True,
                'message': f'Face captured successfully ({sample_count}/{app.config["FACE_SAMPLES_PER_EMPLOYEE"]})',
                'sample_count': sample_count,
                'required_samples': app.config['FACE_SAMPLES_PER_EMPLOYEE']
            })
        else:
            os.remove(filepath)
            return jsonify({'success': False, 'message': 'No face detected in image'})
            
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})


# ==================== ATTENDANCE ROUTES ====================

@app.route('/attendance')
def mark_attendance():
    """Attendance marking page"""
    return render_template('attendance/mark.html')


@app.route('/api/mark-attendance', methods=['POST'])
def api_mark_attendance():
    """API endpoint to mark attendance using face recognition"""
    try:
        image_file = request.files.get('image')
        
        if not image_file:
            return jsonify({'success': False, 'message': 'No image provided'})
        
        # Save temporary image
        temp_path = os.path.join(app.config['UPLOAD_FOLDER'], 'temp_attendance.jpg')
        image_file.save(temp_path)
        
        # Generate face encoding
        face_encoding = face_system.generate_face_encoding(temp_path)
        os.remove(temp_path)
        
        if face_encoding is None:
            return jsonify({'success': False, 'message': 'No face detected'})
        
        # Get all known face encodings
        all_face_data = FaceData.query.all()
        known_encodings = [(fd.get_encoding(), fd.employee_id) for fd in all_face_data]
        
        # Compare faces
        match_found, employee_id, confidence = face_system.compare_faces(known_encodings, face_encoding)
        
        if not match_found:
            return jsonify({'success': False, 'message': 'Face not recognized'})
        
        # Get employee
        employee = Employee.query.get(employee_id)
        
        # Check today's attendance
        today = date.today()
        attendance = Attendance.query.filter_by(
            employee_id=employee_id,
            date=today
        ).first()
        
        current_time = datetime.now().time()
        
        if not attendance:
            # First check-in of the day
            status = 'On-time' if current_time <= app.config['OFFICE_START_TIME'] else 'Late'
            
            attendance = Attendance(
                employee_id=employee_id,
                date=today,
                check_in=current_time,
                status=status
            )
            db.session.add(attendance)
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': f'Welcome {employee.name}! Checked in at {current_time.strftime("%I:%M %p")}',
                'employee': employee.name,
                'status': status,
                'action': 'check-in',
                'confidence': f'{confidence:.1%}'
            })
        else:
            # Check-out
            if attendance.check_out:
                return jsonify({
                    'success': False,
                    'message': f'{employee.name} already checked out today'
                })
            
            attendance.check_out = current_time
            db.session.commit()
            
            return jsonify({
                'success': True,
                'message': f'Goodbye {employee.name}! Checked out at {current_time.strftime("%I:%M %p")}',
                'employee': employee.name,
                'action': 'check-out',
                'confidence': f'{confidence:.1%}'
            })
            
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)})


# ==================== INITIALIZATION ====================

def init_db():
    """Initialize database and create default admin"""
    with app.app_context():
        db.create_all()
        
        # Create default admin if not exists
        if not Admin.query.filter_by(email=Config.DEFAULT_ADMIN_EMAIL).first():
            admin = Admin(
                email=Config.DEFAULT_ADMIN_EMAIL,
                name='System Administrator'
            )
            admin.set_password(Config.DEFAULT_ADMIN_PASSWORD)
            db.session.add(admin)
            db.session.commit()
            print(f"Default admin created: {Config.DEFAULT_ADMIN_EMAIL}")


if __name__ == '__main__':
    init_db()
    app.run(debug=True, host='0.0.0.0', port=5000)
