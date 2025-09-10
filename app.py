from flask import Flask, render_template, request, redirect, url_for, session, flash, abort
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
from datetime import datetime
import os
import uuid
from flask_migrate import Migrate
import functools
from pytz import timezone
from sqlalchemy import Sequence

app = Flask(__name__)
app.config.from_object('config.Config')
# Upload folder config
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), 'static/uploads')
os.makedirs(UPLOAD_FOLDER, exist_ok=True)
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

db = SQLAlchemy(app)
migrate = Migrate(app, db)

class User1(db.Model):
    __tablename__ = 'User1'

    id = db.Column(db.Integer, Sequence('user1_seq'), primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password_hash = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), nullable=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

class Entry(db.Model):
    __tablename__ = 'entry'

    id = db.Column(db.Integer, Sequence('entry_seq'), primary_key=True)
    name = db.Column("NAME",db.String(120), nullable=False)
    staffNo = db.Column("STAFFNO",db.String(80), nullable=False)
    designation = db.Column("DESIGNATION",db.String(100), nullable=False)
    department = db.Column("DEPARTMENT",db.String(100), nullable=False)
    superDate = db.Column("SUPERDATE",db.String(20), nullable=False)  # ISO date string YYYY-MM-DD
    confirmed = db.Column("CONFIRMED",db.Boolean, default=False)

    # Toolgrib certification
    remarks = db.Column(db.Text, nullable=True)
    signature = db.Column(db.String(200), nullable=True)
    signature_image = db.Column(db.String(300), nullable=True)
    toolgrib_timestamp = db.Column(db.DateTime, nullable=True)

    # Library certification
    library_remarks = db.Column(db.Text, nullable=True)
    library_signature = db.Column(db.String(200), nullable=True)
    library_signature_image = db.Column(db.String(300), nullable=True)
    library_timestamp = db.Column(db.DateTime, nullable=True)

    # DTG certification
    recovery_rupees = db.Column(db.Float, nullable=True)
    dtg_remarks = db.Column(db.Text, nullable=True)
    dtg_signature = db.Column(db.String(200), nullable=True)
    dtg_signature_image = db.Column(db.String(300), nullable=True)
    dtg_timestamp = db.Column(db.DateTime, nullable=True)

    # HRM Estate certification
    quarters_number = db.Column(db.String(50), nullable=True)
    hrm_remarks = db.Column(db.Text, nullable=True)
    hrm_signature = db.Column(db.String(200), nullable=True)
    hrm_signature_image = db.Column(db.String(300), nullable=True)
    hrm_timestamp = db.Column(db.DateTime, nullable=True)

    # Finance certification
    ta_advance = db.Column(db.Float, nullable=True)
    festival_advance = db.Column(db.Float, nullable=True)
    medical_advance = db.Column(db.Float, nullable=True)
    dept_advance = db.Column(db.Float, nullable=True)
    mobile_handset_reimb = db.Column(db.Float, nullable=True)
    furniture_amount = db.Column(db.Float, nullable=True)
    furnishing_amount = db.Column(db.Float, nullable=True)
    laptop_details = db.Column(db.Text, nullable=True)

    finance_remarks = db.Column(db.Text, nullable=True)
    finance_signature = db.Column(db.String(200), nullable=True)
    finance_signature_image = db.Column(db.String(300), nullable=True)
    finance_timestamp = db.Column(db.DateTime, nullable=True)

    recreation_remarks = db.Column(db.Text, nullable=True)
    recreation_signature = db.Column(db.String(200), nullable=True)
    recreation_signature_image = db.Column(db.String(300), nullable=True)
    recreation_timestamp = db.Column(db.DateTime, nullable=True)

    palar_remarks = db.Column(db.Text, nullable=True)
    palar_signature = db.Column(db.String(200), nullable=True)
    palar_signature_image = db.Column(db.String(300), nullable=True)
    palar_timestamp = db.Column(db.DateTime, nullable=True)

    relieving_remarks = db.Column(db.Text, nullable=True)
    relieving_signature = db.Column(db.String(200), nullable=True)
    relieving_signature_image = db.Column(db.String(300), nullable=True)
    relieving_timestamp = db.Column(db.DateTime, nullable=True)
  
    final_remarks = db.Column(db.Text, nullable=True)
    final_signature = db.Column(db.String(200), nullable=True)
    final_signature_image = db.Column(db.String(300), nullable=True)
    final_time = db.Column(db.String(10), nullable=True)  # e.g., "16:45"
    final_date = db.Column(db.String(20), nullable=True)  # e.g., "2025-07-05"
    final_timestamp = db.Column(db.DateTime, nullable=True)

    @property
    def all_certifications_done_except_admin(self):
        return all([
            self.toolgrib_timestamp,
            self.library_timestamp,
            self.dtg_timestamp,
            self.hrm_timestamp,
            self.finance_timestamp,
            self.recreation_timestamp,
            self.palar_timestamp,
            self.relieving_timestamp,
            self.final_timestamp,
        ])

# Initialize DB and create default users if not exist
def init_db():
    os.makedirs(os.path.join(os.path.dirname(__file__), 'instance'), exist_ok=True)
    db.create_all()

    defaults = [
        ('admin', 'adminpass', 'admin'),
        ('employee', 'employeepass', 'employee'),
        ('toolgrib', 'toolgribpass', 'toolgrib'),
        ('library', 'librarypass', 'library'),
        ('dtg', 'dtgpass', 'dtg'),
        ('hrm_estate', 'hrmestatepass', 'hrm_estate'),
        ('finance', 'financepass', 'finance'),
        ('recreation_club', 'recreationclubpass', 'recreation_club'),
        ('palar_club', 'palarclubpass', 'palar_club'),
        ('relieving_dept', 'relievingpass', 'relieving_dept'),
        ('final_settlement', 'finalpass', 'final_settlement'),
    ]

    for username, pwd, role in defaults:
        if not User1.query.filter_by(username=username).first():
            user = User1(username=username, role=role)
            user.set_password(pwd)
            db.session.add(user)
    db.session.commit()

# Helpers
def current_user():
    user_id = session.get('user_id')
    if user_id:
        return User1.query.get(user_id)
    return None

def login_required(role=None):
    def decorator(f):
        @functools.wraps(f)
        def decorated_function(*args, **kwargs):
            user = current_user()
            if not user:
                flash("Please login first.", "warning")
                return redirect(url_for('login', role='employee'))
            if role and user.role != role:
                flash("Unauthorized access.", "danger")
                return redirect(url_for('home'))
            return f(*args, **kwargs)
        return decorated_function
    return decorator

ROLE_DASHBOARD = {
    'employee': 'employee',
    'admin': 'review',
    'toolgrib': 'toolgrib_dashboard',
    'library': 'library_dashboard',
    'dtg': 'dtg_dashboard',
    'hrm_estate': 'hrm_estate_dashboard',
    'finance': 'finance_dashboard',
    'recreation_club': 'recreation_club_dashboard',
    'palar_club': 'palar_club_dashboard',
    'relieving_dept': 'relieving_dept_dashboard',
    'final_settlement': 'final_settlement_dashboard',  
}

# Routes
@app.route('/')
def home():
    user = current_user()
    return render_template('home.html', user=user)

@app.route('/login/<role>', methods=['GET', 'POST'])
def login(role):
    if role not in ROLE_DASHBOARD:
        flash("Invalid role specified.", "danger")
        return redirect(url_for('home'))
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User1.query.filter_by(username=username, role=role).first()
        if user and user.check_password(password):
            session['user_id'] = user.id
            flash(f"Logged in successfully as {role}.", "success")
            return redirect(url_for(ROLE_DASHBOARD[role]))
        else:
            error = "Invalid username or password."
            return render_template('login.html', role=role, error=error)
    return render_template('login.html', role=role)

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    flash("Logged out successfully.", "info")
    return redirect(url_for('home'))

# Employee
@app.route('/employee', methods=['GET', 'POST'])
@login_required(role='employee')
def employee():
    user = current_user()
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        staffNo = request.form.get('staffNo', '').strip()
        designation = request.form.get('designation', '').strip()
        department = request.form.get('department', '').strip()
        superDate = request.form.get('superDate', '').strip()

        if not all([name, staffNo, designation, department, superDate]):
            flash("All fields are mandatory. Please fill all fields.", "danger")
            return render_template('employee.html', user=user)

        entry = Entry(name=name, staffNo=staffNo, designation=designation,
                      department=department, superDate=superDate)
        db.session.add(entry)
        db.session.commit()
        flash("Entry submitted successfully!", "success")
        return redirect(url_for('employee'))

    entries = Entry.query.all()
    return render_template('employee.html', user=user, entries=entries)

@app.route('/review')
@login_required(role='admin')
def review():
    user = current_user()
    entries = Entry.query.order_by(Entry.id.desc()).all()
    for entry in entries:
        if isinstance(entry.superDate, str):
            try:
                entry.superDate = datetime.strptime(entry.superDate, '%Y-%m-%d')
            except ValueError:
                entry.superDate = None

    return render_template('review.html', user=user, entries=entries)

@app.route('/review/<int:id>', methods=['POST'])
@login_required(role='admin')
def confirm(id):
    entry = Entry.query.get_or_404(id)

    # Check if all certifications except final_timestamp are done
    certifications_except_final_done = all([
        entry.toolgrib_timestamp,
        entry.library_timestamp,
        entry.dtg_timestamp,
        entry.hrm_timestamp,
        entry.finance_timestamp,
        entry.recreation_timestamp,
        entry.palar_timestamp,
        entry.relieving_timestamp,
    ])

    # If all certifications except final done and final_timestamp is missing, set it now
    if certifications_except_final_done and not entry.final_timestamp:
        entry.final_timestamp = datetime.now(timezone("Asia/Kolkata"))
  
    # Now check if all certifications including final_timestamp are done
    certifications_done = all([
        entry.toolgrib_timestamp,
        entry.library_timestamp,
        entry.dtg_timestamp,
        entry.hrm_timestamp,
        entry.finance_timestamp,
        entry.recreation_timestamp,
        entry.palar_timestamp,
        entry.relieving_timestamp,
        entry.final_timestamp,
    ])

    # Mark confirmed True only if all certifications done (including final)
    if certifications_done:
        entry.confirmed = True

    db.session.commit()
    flash(f"Entry for {entry.name} confirmed.", "success")
    return redirect(url_for('review'))

from sqlalchemy import and_

@app.route('/report', methods=['GET', 'POST'])
@login_required(role='admin')
def report():
    entries = []

    if request.method == 'POST':
        from_date_str = request.form.get('from_date')  # 'YYYY-MM-DD'
        to_date_str = request.form.get('to_date')

        if from_date_str and to_date_str:
            try:
                from_date = datetime.strptime(from_date_str, '%Y-%m-%d')
                to_date = datetime.strptime(to_date_str, '%Y-%m-%d').replace(hour=23, minute=59, second=59)

                entries = Entry.query.filter(
                    and_(
                        Entry.final_timestamp >= from_date,
                        Entry.final_timestamp <= to_date
                    )
                ).all()

                # Format dates for display
                for entry in entries:
                    try:
                        entry.superDateFormatted = datetime.strptime(entry.superDate, '%Y-%m-%d').strftime('%d-%m-%Y')
                    except Exception:
                        entry.superDateFormatted = 'Invalid Date'
            except ValueError:
                flash('Invalid date format. Please use DD-MM-YYYY.', 'danger')

    return render_template('report.html', entries=entries)

# Toolgrib routes
@app.route('/toolgrib_dashboard')
@login_required(role='toolgrib')
def toolgrib_dashboard():
    user = current_user()
    entries = Entry.query.filter(
        Entry.toolgrib_timestamp == None
    ).all()
    return render_template('toolgrib_dashboard.html', user=user, entries=entries)

@app.route('/toolgrib/<int:id>', methods=['GET', 'POST'])
@login_required(role='toolgrib')
def toolgrib(id):
    user = current_user()
    entry = Entry.query.get_or_404(id)
    if request.method == 'POST':
        remarks = request.form.get('remarks', '').strip()
        signature = request.form.get('signature', '').strip()

        if not remarks or not signature:
            flash("Remarks and signature are mandatory.", "danger")
            return render_template('toolgrib.html', user=user, entry=entry)
        
        entry.remarks = remarks
        entry.signature = signature

        file = request.files.get('signature_image')
        if file and file.filename != '':
            filename = secure_filename(file.filename)
            unique_filename = str(uuid.uuid4()) + "_" + filename
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
            file.save(filepath)
            entry.signature_image = '/static/uploads/' + unique_filename

        entry.toolgrib_timestamp = datetime.now(timezone("Asia/Kolkata"))
        db.session.commit()
        flash("Toolgrib certification saved.", "success")
        return redirect(url_for('toolgrib_dashboard'))

    return render_template('toolgrib.html', user=user, entry=entry)

@app.route('/library_dashboard')
@login_required(role='library')
def library_dashboard():
    user = current_user()
    entries = Entry.query.filter(
        Entry.library_timestamp == None
    ).all()
    return render_template('library_dashboard.html', user=user, entries=entries)

@app.route('/library_certify/<int:id>', methods=['GET', 'POST'])
@login_required(role='library')
def library_certify(id):
    user = current_user()
    entry = Entry.query.get_or_404(id)
    if request.method == 'POST':
        remarks = request.form.get('remarks', '').strip()
        signature = request.form.get('signature', '').strip()

        if not remarks or not signature:
            flash("Remarks and signature are mandatory.", "danger")
            return render_template('library_certify.html', user=user, entry=entry)

        entry.library_remarks = remarks
        entry.library_signature = signature

        file = request.files.get('signature_image')
        if file and file.filename != '':
            filename = secure_filename(file.filename)
            unique_filename = str(uuid.uuid4()) + "_" + filename
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
            file.save(filepath)
            entry.library_signature_image = '/static/uploads/' + unique_filename

        entry.library_timestamp = datetime.now(timezone("Asia/Kolkata"))

        db.session.commit()
        flash("Library certification saved.", "success")
        return redirect(url_for('library_dashboard'))

    return render_template('library_certify.html', user=user, entry=entry)

@app.route('/dtg_dashboard')
@login_required(role='dtg')
def dtg_dashboard():
    user = current_user()
    entries = Entry.query.filter(
        Entry.dtg_timestamp == None
    ).all()
    return render_template('dtg_dashboard.html', user=user, entries=entries)

@app.route('/dtg/<int:id>', methods=['GET', 'POST'])
@login_required(role='dtg')
def dtg(id):
    user = current_user()
    entry = Entry.query.get_or_404(id)
    if request.method == 'POST':
        recovery_rupees = request.form.get('recovery_rupees', '').strip()
        remarks = request.form.get('remarks', '').strip()
        signature = request.form.get('signature', '').strip()

        # Validate
        if not recovery_rupees or not remarks or not signature:
            flash("Recovery rupees, remarks, and signature are mandatory.", "danger")
            return render_template('dtg.html', user=user, entry=entry)
        try:
            recovery_rupees_float = float(recovery_rupees)
        except ValueError:
            flash("Recovery rupees must be a valid number.", "danger")
            return render_template('dtg.html', user=user, entry=entry)

        entry.recovery_rupees = recovery_rupees_float
        entry.dtg_remarks = remarks
        entry.dtg_signature = signature

        file = request.files.get('signature_image')
        if file and file.filename != '':
            filename = secure_filename(file.filename)
            unique_filename = str(uuid.uuid4()) + "_" + filename
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
            file.save(filepath)
            entry.dtg_signature_image = '/static/uploads/' + unique_filename

        entry.dtg_timestamp = datetime.now(timezone("Asia/Kolkata"))

        db.session.commit()
        flash("DTG certification saved.", "success")
        return redirect(url_for('dtg_dashboard'))

    return render_template('dtg.html', user=user, entry=entry)

@app.route('/hrm_estate_dashboard')
@login_required(role='hrm_estate')
def hrm_estate_dashboard():
    user = current_user()
    entries = Entry.query.filter(
        Entry.hrm_timestamp == None
    ).all()
    return render_template('hrm_estate_dashboard.html', user=user, entries=entries)

@app.route('/hrm_estate_certify/<int:id>', methods=['GET', 'POST'])
@login_required(role='hrm_estate')
def hrm_estate_certify(id):
    user = current_user()
    entry = Entry.query.get_or_404(id)
    if request.method == 'POST':
        quarters_number = request.form.get('quarters_number', '').strip()
        remarks = request.form.get('remarks', '').strip()
        signature = request.form.get('signature', '').strip()

        if not quarters_number or not remarks or not signature:
            flash("Quarters number, remarks, and signature are mandatory.", "danger")
            return render_template('hrm_estate_certify.html', user=user, entry=entry)

        entry.quarters_number = quarters_number
        entry.hrm_remarks = remarks
        entry.hrm_signature = signature

        file = request.files.get('signature_image')
        if file and file.filename != '':
            filename = secure_filename(file.filename)
            unique_filename = str(uuid.uuid4()) + "_" + filename
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
            file.save(filepath)
            entry.hrm_signature_image = '/static/uploads/' + unique_filename

        entry.hrm_timestamp = datetime.now(timezone("Asia/Kolkata"))

        db.session.commit()
        flash("HRM Estate certification saved.", "success")
        return redirect(url_for('hrm_estate_dashboard'))

    return render_template('hrm_estate_certify.html', user=user, entry=entry)

@app.route('/finance_dashboard')
@login_required(role='finance')
def finance_dashboard():
    user = current_user()
    entries = Entry.query.filter(
        Entry.finance_timestamp == None
    ).all()
    return render_template('finance_dashboard.html', user=user, entries=entries)

@app.route('/finance_certify/<int:id>', methods=['GET', 'POST'])
@login_required(role='finance')
def finance_certify(id):
    user = current_user()
    entry = Entry.query.get_or_404(id)

    if request.method == 'POST':
        # Helper to safely parse float values
        def safe_float(value):
            try:
                return float(value)
            except (TypeError, ValueError):
                return 0.0

        # Extract and validate mandatory fields (example: remarks and signature mandatory)
        remarks = request.form.get('remarks', '').strip()
        signature = request.form.get('signature', '').strip()

        if not remarks or not signature:
            flash("Remarks and signature are mandatory.", "danger")
            return render_template('finance_certify.html', user=user, entry=entry)

        # Update entry fields
        entry.ta_advance = safe_float(request.form.get('ta_advance'))
        entry.festival_advance = safe_float(request.form.get('festival_advance'))
        entry.medical_advance = safe_float(request.form.get('medical_advance'))
        entry.dept_advance = safe_float(request.form.get('dept_advance'))
        entry.mobile_handset_reimb = safe_float(request.form.get('mobile_handset_reimb'))
        entry.furniture_amount = safe_float(request.form.get('furniture_amount'))
        entry.furnishing_amount = safe_float(request.form.get('furnishing_amount'))

        entry.laptop_details = request.form.get('laptop_details', '').strip()
        entry.finance_remarks = remarks
        entry.finance_signature = signature

        # Handle signature image upload
        file = request.files.get('signature_image')
        if file and file.filename != '':
            filename = secure_filename(file.filename)
            unique_filename = f"{uuid.uuid4().hex}_{filename}"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
            try:
                file.save(filepath)
                entry.finance_signature_image = '/static/uploads/' + unique_filename
            except Exception as e:
                flash(f"Failed to save signature image: {e}", "danger")

        entry.finance_timestamp = datetime.now(timezone("Asia/Kolkata"))

        db.session.commit()
        flash("Finance certification saved.", "success")
        return redirect(url_for('finance_dashboard'))

    return render_template('finance_certify.html', user=user, entry=entry)

@app.route('/recreation_club_dashboard')
@login_required(role='recreation_club')
def recreation_club_dashboard():
    user = current_user()
    entries = Entry.query.filter(
        Entry.recreation_timestamp == None
    ).all()
    return render_template('recreation_club_dashboard.html', user=user, entries=entries)

@app.route('/recreation_club_certify/<int:id>', methods=['GET', 'POST'])
@login_required(role='recreation_club')
def recreation_club_certify(id):
    user = current_user()
    entry = Entry.query.get_or_404(id)

    if request.method == 'POST':
        remarks = request.form.get('remarks', '').strip()
        signature = request.form.get('signature', '').strip()

        if not remarks or not signature:
            flash("Remarks and signature are mandatory.", "danger")
            return render_template('recreation_club_certify.html', user=user, entry=entry)

        entry.recreation_remarks = remarks
        entry.recreation_signature = signature

        file = request.files.get('signature_image')
        if file and file.filename != '':
            filename = secure_filename(file.filename)
            unique_filename = str(uuid.uuid4()) + "_" + filename
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
            file.save(filepath)
            entry.recreation_signature_image = '/static/uploads/' + unique_filename

        entry.recreation_timestamp = datetime.now(timezone("Asia/Kolkata"))

        db.session.commit()
        flash("Recreation Club certification saved.", "success")
        return redirect(url_for('recreation_club_dashboard'))

    return render_template('recreation_club_certify.html', user=user, entry=entry)

@app.route('/palar_club_dashboard')
@login_required(role='palar_club')
def palar_club_dashboard():
    user = current_user()
    entries = Entry.query.filter(
        Entry.palar_timestamp == None
    ).all()
    return render_template('palar_club_dashboard.html', user=user, entries=entries)
@app.route('/palar_club_certify/<int:id>', methods=['GET', 'POST'])
@login_required(role='palar_club')
def palar_club_certify(id):
    user = current_user()
    entry = Entry.query.get_or_404(id)

    if request.method == 'POST':
        remarks = request.form.get('remarks', '').strip()
        signature = request.form.get('signature', '').strip()

        if not remarks or not signature:
            flash("Remarks and signature are mandatory.", "danger")
            return render_template('palar_club_certify.html', user=user, entry=entry)

        entry.palar_remarks = remarks
        entry.palar_signature = signature

        file = request.files.get('signature_image')
        if file and file.filename != '':
            filename = secure_filename(file.filename)
            unique_filename = str(uuid.uuid4()) + "_" + filename
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
            file.save(filepath)
            entry.palar_signature_image = '/static/uploads/' + unique_filename

        entry.palar_timestamp = datetime.now(timezone("Asia/Kolkata"))

        db.session.commit()
        flash("Palar Club certification saved.", "success")
        return redirect(url_for('palar_club_dashboard'))

    return render_template('palar_club_certify.html', user=user, entry=entry)

@app.route('/relieving_dept_dashboard')
@login_required(role='relieving_dept')
def relieving_dept_dashboard():
    user = current_user()
    entries = Entry.query.filter(
        Entry.relieving_timestamp == None
    ).all()
    return render_template('relieving_dept_dashboard.html', user=user, entries=entries)

@app.route('/relieving_dept_certify/<int:id>', methods=['GET', 'POST'])
@login_required(role='relieving_dept')
def relieving_dept_certify(id):
    user = current_user()
    entry = Entry.query.get_or_404(id)

    if request.method == 'POST':
        remarks = request.form.get('remarks', '').strip()
        signature = request.form.get('signature', '').strip()

        if not remarks or not signature:
            flash("Remarks and signature are mandatory.", "danger")
            return render_template('relieving_dept_certify.html', user=user, entry=entry)

        entry.relieving_remarks = remarks
        entry.relieving_signature = signature

        file = request.files.get('signature_image')
        if file and file.filename != '':
            filename = secure_filename(file.filename)
            unique_filename = str(uuid.uuid4()) + "_" + filename
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
            file.save(filepath)
            entry.relieving_signature_image = '/static/uploads/' + unique_filename

        entry.relieving_timestamp = datetime.now(timezone("Asia/Kolkata"))

        db.session.commit()
        flash("Relieving Department certification saved.", "success")
        return redirect(url_for('relieving_dept_dashboard'))

    return render_template('relieving_dept_certify.html', user=user, entry=entry)

@app.route('/final_settlement_dashboard')
@login_required(role='final_settlement')  # or create a new role like 'final_settlement'
def final_settlement_dashboard():
    user = current_user()
    entries = Entry.query.filter(
        Entry.final_timestamp == None
    ).all()
    return render_template('final_settlement_dashboard.html', user=user, entries=entries)

@app.route('/final_settlement_certify/<int:id>', methods=['GET', 'POST'])
@login_required(role='final_settlement')  # or the relevant role
def final_settlement_certify(id):
    user = current_user()
    entry = Entry.query.get_or_404(id)

    if request.method == 'POST':
        remarks = request.form.get('remarks', '').strip()
        signature = request.form.get('signature', '').strip()
        surrender_time = request.form.get('surrender_time', '').strip()
        surrender_date = request.form.get('surrender_date', '').strip()

        if not all([remarks, signature, surrender_time, surrender_date]):
            flash("All fields are required.", "danger")
            return render_template('final_settlement_certify.html', user=user, entry=entry)

        entry.final_remarks = remarks
        entry.final_signature = signature
        entry.final_time = surrender_time
        entry.final_date = surrender_date

        file = request.files.get('signature_image')
        if file and file.filename != '':
            filename = secure_filename(file.filename)
            unique_filename = f"{uuid.uuid4()}_{filename}"
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
            file.save(filepath)
            entry.final_signature_image = '/static/uploads/' + unique_filename

        entry.final_timestamp = datetime.now(timezone("Asia/Kolkata"))
        db.session.commit()
        flash("Final Settlement certification saved.", "success")
        return redirect(url_for('final_settlement_dashboard'))

    return render_template('final_settlement_certify.html', user=user, entry=entry)

if __name__ == '__main__':
    with app.app_context():
        init_db()
    app.run(debug=True)

