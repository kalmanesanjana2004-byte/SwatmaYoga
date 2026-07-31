"""
Swatma Yoga & Therapy – Flask Backend
Enquiry handling + Owner Admin Dashboard + Email Notifications
"""

from flask import (
    Flask, request, jsonify, send_from_directory,
    render_template, redirect, url_for, session, flash
)
import os, json, re, smtplib, uuid
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from functools import wraps

app = Flask(__name__, template_folder='templates', static_folder='.', static_url_path='')
app.secret_key = os.environ.get('SECRET_KEY', 'swatma-secret-key-2026')

# ─── CONFIG (set via environment variables in production) ────────────────────
ADMIN_USERNAME = os.environ.get('ADMIN_USER', 'admin')
ADMIN_PASSWORD = os.environ.get('ADMIN_PASS', 'swatma2026')

# Email config — fill these in or set as env vars
OWNER_EMAIL    = os.environ.get('OWNER_EMAIL', '')        # owner receives notifications here
SMTP_FROM      = os.environ.get('SMTP_FROM', '')          # Gmail address used to send
SMTP_PASSWORD  = os.environ.get('SMTP_PASS', '')          # Gmail app password
SMTP_HOST      = 'smtp.gmail.com'
SMTP_PORT      = 587

LOG_PATH = os.path.join(os.path.dirname(__file__), 'enquiries.json')
SERVICE_LABELS = {
    'group':    'Group Yoga',
    'therapy':  'Yoga Therapy',
    'prenatal': 'Prenatal Yoga',
    'postnatal':'Postnatal Yoga',
    'personal': 'Personal Yoga',
    'enquiry':  'General Enquiry',
}

# ─── HELPERS ─────────────────────────────────────────────────────────────────

def load_enquiries():
    if not os.path.exists(LOG_PATH):
        return []
    try:
        with open(LOG_PATH, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return []

def save_enquiries(enquiries):
    with open(LOG_PATH, 'w', encoding='utf-8') as f:
        json.dump(enquiries, f, indent=2, ensure_ascii=False)

def validate_enquiry(data):
    errors = {}
    name = (data.get('fullName') or '').strip()
    if not name:
        errors['fullName'] = 'Full name is required.'
    phone = (data.get('phone') or '').strip()
    if not phone:
        errors['phone'] = 'Phone number is required.'
    elif not re.match(r'^[0-9+\s\-()\u0966-\u096F]{7,15}$', phone):
        errors['phone'] = 'Please enter a valid phone number.'
    email = (data.get('email') or '').strip()
    if email and not re.match(r'^[^\s@]+@[^\s@]+\.[^\s@]+$', email):
        errors['email'] = 'Please enter a valid email address.'
    service = (data.get('service') or '').strip()
    if not service:
        errors['service'] = 'Please select a service.'
    elif service not in SERVICE_LABELS:
        errors['service'] = 'Invalid service selected.'
    return errors

def send_owner_email(enquiry):
    """Send notification email to owner. Silently skips if SMTP not configured."""
    if not OWNER_EMAIL or not SMTP_FROM or not SMTP_PASSWORD:
        return
    try:
        service_label = SERVICE_LABELS.get(enquiry['service'], enquiry['service'])
        subject = f"New Session Enquiry – {enquiry['fullName']} ({service_label})"
        body = f"""
New enquiry received on Swatma Yoga & Therapy website.

────────────────────────────
  Name    : {enquiry['fullName']}
  Phone   : {enquiry['phone']}
  Email   : {enquiry.get('email') or '—'}
  Service : {service_label}
  Date    : {enquiry.get('prefDate') or '—'}
  Time    : {enquiry.get('prefTime') or '—'}
  Message : {enquiry.get('message') or '—'}
────────────────────────────
  Submitted: {enquiry['timestamp']}
────────────────────────────

View all enquiries: http://127.0.0.1:5000/admin/dashboard
"""
        msg = MIMEMultipart()
        msg['From'] = SMTP_FROM
        msg['To'] = OWNER_EMAIL
        msg['Subject'] = subject
        msg.attach(MIMEText(body, 'plain'))
        with smtplib.SMTP(SMTP_HOST, SMTP_PORT) as server:
            server.starttls()
            server.login(SMTP_FROM, SMTP_PASSWORD)
            server.sendmail(SMTP_FROM, OWNER_EMAIL, msg.as_string())
        app.logger.info(f'Owner email sent for enquiry {enquiry["id"]}')
    except Exception as e:
        app.logger.warning(f'Email send failed: {e}')

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if not session.get('admin_logged_in'):
            return redirect(url_for('admin_login'))
        return f(*args, **kwargs)
    return decorated

# ─── PUBLIC SITE ROUTES ───────────────────────────────────────────────────────

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/about.html')
def about():
    return send_from_directory('.', 'about.html')

@app.route('/services.html')
def services():
    return send_from_directory('.', 'services.html')

@app.route('/yoga-therapy.html')
def yoga_therapy():
    return send_from_directory('.', 'yoga-therapy.html')

@app.route('/prenatal.html')
def prenatal():
    return send_from_directory('.', 'prenatal.html')

@app.route('/instructors.html')
def instructors():
    return send_from_directory('.', 'instructors.html')

@app.route('/gallery.html')
def gallery():
    return send_from_directory('.', 'gallery.html')

# ─── FORM SUBMISSION ──────────────────────────────────────────────────────────

@app.route('/submit-enquiry', methods=['POST'])
def submit_enquiry():
    data = request.get_json(silent=True) or request.form.to_dict()
    errors = validate_enquiry(data)
    if errors:
        return jsonify({'success': False, 'errors': errors}), 400

    enquiry = {
        'id':        str(uuid.uuid4())[:8].upper(),
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'fullName':  data.get('fullName', '').strip(),
        'phone':     data.get('phone', '').strip(),
        'email':     data.get('email', '').strip(),
        'service':   data.get('service', '').strip(),
        'prefDate':  data.get('prefDate', '').strip(),
        'prefTime':  data.get('prefTime', '').strip(),
        'message':   data.get('message', '').strip(),
        'status':    'new',   # new | contacted | confirmed | cancelled
    }

    enquiries = load_enquiries()
    enquiries.insert(0, enquiry)   # newest first
    save_enquiries(enquiries)
    app.logger.info(f'Enquiry #{enquiry["id"]}: {enquiry["fullName"]} | {enquiry["phone"]}')
    send_owner_email(enquiry)

    return jsonify({
        'success': True,
        'message': ('Thank you for contacting Swatma Yoga & Therapy. '
                    'We will get back to you shortly to confirm your session.')
    }), 200

# ─── ADMIN: LOGIN ─────────────────────────────────────────────────────────────

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    if session.get('admin_logged_in'):
        return redirect(url_for('admin_dashboard'))
    error = None
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['admin_logged_in'] = True
            session.permanent = False
            return redirect(url_for('admin_dashboard'))
        error = 'Incorrect username or password.'
    return render_template('admin_login.html', error=error)

@app.route('/admin/logout')
def admin_logout():
    session.clear()
    return redirect(url_for('admin_login'))

# ─── ADMIN: DASHBOARD ─────────────────────────────────────────────────────────

@app.route('/admin/dashboard')
@login_required
def admin_dashboard():
    enquiries = load_enquiries()
    # Stats
    total   = len(enquiries)
    new_cnt = sum(1 for e in enquiries if e.get('status') == 'new')
    today   = datetime.now().strftime('%Y-%m-%d')
    today_cnt = sum(1 for e in enquiries if e.get('timestamp', '').startswith(today))
    service_filter = request.args.get('service', '')
    status_filter  = request.args.get('status', '')
    search         = request.args.get('q', '').strip().lower()
    filtered = enquiries
    if service_filter:
        filtered = [e for e in filtered if e.get('service') == service_filter]
    if status_filter:
        filtered = [e for e in filtered if e.get('status') == status_filter]
    if search:
        filtered = [e for e in filtered if
                    search in e.get('fullName','').lower() or
                    search in e.get('phone','').lower() or
                    search in e.get('email','').lower()]
    return render_template('admin_dashboard.html',
        enquiries=filtered, total=total, new_cnt=new_cnt,
        today_cnt=today_cnt, service_labels=SERVICE_LABELS,
        service_filter=service_filter, status_filter=status_filter,
        search=search)

# ─── ADMIN: UPDATE STATUS ─────────────────────────────────────────────────────

@app.route('/admin/update-status', methods=['POST'])
@login_required
def update_status():
    enq_id  = request.form.get('id', '')
    new_status = request.form.get('status', '')
    valid_statuses = ['new', 'contacted', 'confirmed', 'cancelled']
    if new_status not in valid_statuses:
        flash('Invalid status.', 'error')
        return redirect(url_for('admin_dashboard'))
    enquiries = load_enquiries()
    for e in enquiries:
        if e.get('id') == enq_id:
            e['status'] = new_status
            break
    save_enquiries(enquiries)
    flash(f'Enquiry #{enq_id} marked as {new_status}.', 'success')
    return redirect(url_for('admin_dashboard'))

# ─── ADMIN: DELETE ────────────────────────────────────────────────────────────

@app.route('/admin/delete', methods=['POST'])
@login_required
def delete_enquiry():
    enq_id = request.form.get('id', '')
    enquiries = load_enquiries()
    enquiries = [e for e in enquiries if e.get('id') != enq_id]
    save_enquiries(enquiries)
    flash(f'Enquiry #{enq_id} deleted.', 'success')
    return redirect(url_for('admin_dashboard'))

# ─── HEALTH CHECK ─────────────────────────────────────────────────────────────

@app.route('/health')
def health():
    return jsonify({'status': 'ok', 'site': 'Swatma Yoga & Therapy'}), 200

# ─── RUN ──────────────────────────────────────────────────────────────────────

if __name__ == '__main__':
    print('\n' + '='*55)
    print('  Swatma Yoga & Therapy – Dev Server')
    print('='*55)
    print('  Site:      http://127.0.0.1:5000')
    print('  Admin:     http://127.0.0.1:5000/admin/login')
    print(f'  User:      {ADMIN_USERNAME}')
    print(f'  Password:  {ADMIN_PASSWORD}')
    print('  Press Ctrl+C to stop\n')
    app.run(debug=True, host='127.0.0.1', port=5000)
