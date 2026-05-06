"""
Smart Attendance System - Full Upgrade v2
✅ Login System (Admin)
✅ Excel / PDF Report Download
✅ Live Dashboard (Grafana-style)
✅ Register Name / Delete Student / Restrict Unknown Users
"""

from flask import (Flask, render_template, request, jsonify,
                   send_file, redirect, url_for, session)
from flask_login import (LoginManager, UserMixin, login_user,
                         logout_user, login_required, current_user)
from werkzeug.security import generate_password_hash, check_password_hash
import os, re, io, csv, json, shutil
from datetime import datetime, timedelta
from pathlib import Path
from calendar import monthrange

# ── Excel / PDF ───────────────────────────────────────────────────────────────
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.platypus import (SimpleDocTemplate, Table, TableStyle,
                                Paragraph, Spacer)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

# ─────────────────────────────────────────────────────────────────────────────
app = Flask(__name__)
app.config['SECRET_KEY'] = 'smart-attendance-secret-2026'
app.config['UPLOAD_FOLDER']    = 'dataset'
app.config['ATTENDANCE_FOLDER'] = 'attendance'

# ── Flask-Login ───────────────────────────────────────────────────────────────
login_manager = LoginManager(app)
login_manager.login_view = 'login_page'
login_manager.login_message = 'Please login to access this page.'

# ── Admin credentials — loaded from credentials.json (no hardcoding) ─────────
CREDENTIALS_FILE = 'credentials.json'

def load_credentials():
    if os.path.exists(CREDENTIALS_FILE):
        with open(CREDENTIALS_FILE) as f:
            return json.load(f)
    return {'username': 'admin', 'password_hash': '', 'setup_complete': False}

def save_credentials(data):
    with open(CREDENTIALS_FILE, 'w') as f:
        json.dump(data, f, indent=2)

# ── Reset token store (in-memory, expires in 15 min) ─────────────────────────
import secrets, time
reset_tokens = {}   # token -> {'expires': timestamp}

def generate_reset_token():
    token = secrets.token_urlsafe(32)
    reset_tokens[token] = {'expires': time.time() + 900}  # 15 min
    return token

def validate_reset_token(token):
    entry = reset_tokens.get(token)
    if not entry: return False
    if time.time() > entry['expires']:
        del reset_tokens[token]
        return False
    return True

def consume_reset_token(token):
    reset_tokens.pop(token, None)

class AdminUser(UserMixin):
    def __init__(self): self.id = 'admin'

admin_user = AdminUser()

@login_manager.user_loader
def load_user(user_id):
    return admin_user if user_id == 'admin' else None

# ── App data ──────────────────────────────────────────────────────────────────
REGISTERED_USERS_FILE = 'registered_users.json'
VALID_STATUSES = ['Present', 'Absent', 'On Duty', 'Leave', 'Permission']

# ── Registered users management ───────────────────────────────────────────────
def load_registered_users():
    """Load registered users from JSON file."""
    if os.path.exists(REGISTERED_USERS_FILE):
        with open(REGISTERED_USERS_FILE) as f:
            data = json.load(f)
            return data.get('users', [])
    # Default demo users
    return ['Arul', 'Kavin', 'Murugan']

def save_registered_users(users):
    """Save registered users to JSON file."""
    with open(REGISTERED_USERS_FILE, 'w') as f:
        json.dump({
            'users': users,
            'updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }, f, indent=2)

# In-memory list (synced with JSON)
registered_users = load_registered_users()

# Keep known_faces as alias for backward compat
@property
def known_faces():
    return registered_users

# ── Helpers ───────────────────────────────────────────────────────────────────
def initialize_app():
    Path(app.config['UPLOAD_FOLDER']).mkdir(exist_ok=True)
    Path(app.config['ATTENDANCE_FOLDER']).mkdir(exist_ok=True)
    # Ensure registered_users.json exists
    if not os.path.exists(REGISTERED_USERS_FILE):
        save_registered_users(registered_users)

def get_csv_path(date_str):
    return os.path.join(app.config['ATTENDANCE_FOLDER'], f"attendance_{date_str}.csv")

def read_records(date_str):
    path = get_csv_path(date_str)
    if not os.path.exists(path): return []
    with open(path, newline='') as f:
        return list(csv.DictReader(f))

def write_records(date_str, records):
    path = get_csv_path(date_str)
    with open(path, 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=['Name','Date','Time','Status'])
        w.writeheader(); w.writerows(records)

def get_all_dates_with_data():
    """Return sorted list of date strings that have CSV files."""
    dates = []
    folder = app.config['ATTENDANCE_FOLDER']
    for f in os.listdir(folder):
        m = re.match(r'attendance_(\d{4}-\d{2}-\d{2})\.csv', f)
        if m: dates.append(m.group(1))
    return sorted(dates)

# ─────────────────────────────────────────────────────────────────────────────
# PAGES
# ─────────────────────────────────────────────────────────────────────────────

@app.route('/setup', methods=['GET', 'POST'])
def setup_page():
    """First-time setup: create admin password."""
    creds = load_credentials()
    if creds.get('setup_complete'):
        return redirect(url_for('login_page'))
    error = None
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        confirm  = request.form.get('confirm', '')
        if not username or len(username) < 3:
            error = 'Username must be at least 3 characters'
        elif not password or len(password) < 6:
            error = 'Password must be at least 6 characters'
        elif password != confirm:
            error = 'Passwords do not match'
        else:
            creds['username']       = username
            creds['password_hash']  = generate_password_hash(password)
            creds['setup_complete'] = True
            creds['security_question'] = request.form.get('security_question', '').strip()
            creds['security_answer']   = request.form.get('security_answer', '').strip().lower()
            save_credentials(creds)
            return redirect(url_for('login_page'))
    return render_template('setup.html', error=error)


@app.route('/login', methods=['GET', 'POST'])
def login_page():
    # Redirect to setup if not configured
    creds = load_credentials()
    if not creds.get('setup_complete'):
        return redirect(url_for('setup_page'))
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    error = None
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        if (username == creds['username'] and
                check_password_hash(creds['password_hash'], password)):
            login_user(admin_user, remember=True)
            return redirect(request.args.get('next') or url_for('index'))
        error = 'Incorrect username or password'
    return render_template('login.html', error=error)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login_page'))


# ── Forgot Password ───────────────────────────────────────────────────────────

@app.route('/forgot-password', methods=['GET', 'POST'])
def forgot_password():
    creds = load_credentials()
    if not creds.get('setup_complete'):
        return redirect(url_for('setup_page'))

    error   = None
    success = None

    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        answer   = request.form.get('security_answer', '').strip().lower()

        if username != creds.get('username', ''):
            error = 'Username not found'
        elif not creds.get('security_question'):
            # No security question set — show verification code flow
            token = generate_reset_token()
            # In production this would be emailed; here we show it once
            return render_template('forgot_password.html',
                                   show_token=True, token=token,
                                   error=None, success=None)
        else:
            stored_answer = creds.get('security_answer', '').lower()
            if answer != stored_answer:
                error = 'Incorrect answer to security question'
            else:
                token = generate_reset_token()
                return redirect(url_for('reset_password', token=token))

    return render_template('forgot_password.html',
                           creds=creds, error=error, success=success,
                           show_token=False, token=None)


@app.route('/reset-password/<token>', methods=['GET', 'POST'])
def reset_password(token):
    if not validate_reset_token(token):
        return render_template('forgot_password.html',
                               error='Reset link expired or invalid. Please try again.',
                               creds={}, show_token=False, token=None)

    error   = None
    success = None

    if request.method == 'POST':
        new_pw  = request.form.get('new_password', '')
        confirm = request.form.get('confirm_password', '')

        if len(new_pw) < 6:
            error = 'Password must be at least 6 characters'
        elif new_pw != confirm:
            error = 'Passwords do not match'
        else:
            creds = load_credentials()
            creds['password_hash'] = generate_password_hash(new_pw)
            save_credentials(creds)
            consume_reset_token(token)
            success = 'Password reset successfully! You can now login.'
            return render_template('reset_password.html',
                                   token=token, success=success, error=None)

    return render_template('reset_password.html',
                           token=token, error=error, success=success)


@app.route('/api/verify-reset-token')
def api_verify_reset_token():
    token = request.args.get('token', '')
    return jsonify({'valid': validate_reset_token(token)})

@app.route('/')
@login_required
def index():
    return render_template('index.html')

@app.route('/enroll')
@login_required
def enroll_page():
    return render_template('enroll.html')

@app.route('/attendance')
@login_required
def attendance_page():
    return render_template('attendance.html')

@app.route('/reports')
@login_required
def reports_page():
    return render_template('reports.html')

@app.route('/dashboard')
@login_required
def dashboard_page():
    return render_template('dashboard.html')

@app.route('/admin')
@login_required
def admin_page():
    return render_template('admin.html')

@app.route('/about')
@login_required
def about_page():
    return render_template('about.html')

# ─────────────────────────────────────────────────────────────────────────────
# API — ATTENDANCE
# ─────────────────────────────────────────────────────────────────────────────

@app.route('/api/mark_attendance', methods=['POST'])
@login_required
def api_mark_attendance():
    data   = request.get_json()
    name   = data.get('name','').strip()
    status = data.get('status','Present').strip()
    date   = data.get('date', datetime.now().strftime('%Y-%m-%d'))

    if not name:
        return jsonify({'success':False,'message':'Name required'})
    # ── RESTRICT: only registered users ──
    if name not in registered_users:
        return jsonify({'success':False,'message':f'"{name}" is not a registered student'})
    if status not in VALID_STATUSES:
        return jsonify({'success':False,'message':f'Invalid status: {status}'})

    records = read_records(date)
    now     = datetime.now().strftime('%H:%M:%S')
    existing = next((r for r in records if r['Name']==name), None)

    if existing:
        existing['Status'] = status
        existing['Time']   = now
        write_records(date, records)
        return jsonify({'success':True,'updated':True,
                        'message':f"'{name}' updated to {status} at {now}"})

    records.append({'Name':name,'Date':date,'Time':now,'Status':status})
    write_records(date, records)
    return jsonify({'success':True,'updated':False,
                    'message':f"'{name}' marked {status} at {now}"})


@app.route('/api/attendance_by_date')
@login_required
def api_attendance_by_date():
    date    = request.args.get('date', datetime.now().strftime('%Y-%m-%d'))
    records = read_records(date)
    marked  = {r['Name']:r for r in records}
    summary = []

    for name in registered_users:   # ← only registered
        photo_path = os.path.join(app.config['UPLOAD_FOLDER'], name, 'photo.jpg')
        has_photo  = os.path.exists(photo_path)
        if name in marked:
            r = marked[name]
            summary.append({'name':name,'status':r.get('Status','Present'),
                             'time':r.get('Time',''),'has_photo':has_photo,
                             'photo_url':f'/api/face_photo/{name}' if has_photo else None})
        else:
            summary.append({'name':name,'status':'Absent','time':'',
                             'has_photo':has_photo,
                             'photo_url':f'/api/face_photo/{name}' if has_photo else None})

    counts = {s:0 for s in VALID_STATUSES}
    for s in summary: counts[s['status']] = counts.get(s['status'],0)+1

    return jsonify({'date':date,'total':len(registered_users),
                    'counts':counts,'records':summary})


@app.route('/api/today_attendance')
@login_required
def api_today_attendance():
    today   = datetime.now().strftime('%Y-%m-%d')
    records = read_records(today)
    return jsonify({'date':today,'count':len(records),'records':records})


@app.route('/api/calendar_data')
@login_required
def api_calendar_data():
    year  = int(request.args.get('year',  datetime.now().year))
    month = int(request.args.get('month', datetime.now().month))
    _, days = monthrange(year, month)
    data = {}
    for d in range(1, days+1):
        ds = f"{year}-{month:02d}-{d:02d}"
        recs = read_records(ds)
        if recs:
            data[ds] = {
                'present': sum(1 for r in recs if r.get('Status')=='Present'),
                'total_marked': len(recs)
            }
    return jsonify({'year':year,'month':month,'data':data})

# ─────────────────────────────────────────────────────────────────────────────
# API — DASHBOARD (Grafana-style)
# ─────────────────────────────────────────────────────────────────────────────

@app.route('/api/dashboard_stats')
@login_required
def api_dashboard_stats():
    today = datetime.now().strftime('%Y-%m-%d')
    today_records = read_records(today)
    today_counts  = {s:0 for s in VALID_STATUSES}
    for r in today_records:
        today_counts[r.get('Status','Present')] = today_counts.get(r.get('Status','Present'),0)+1

    # Last 7 days trend
    trend = []
    for i in range(6,-1,-1):
        d = (datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d')
        recs = read_records(d)
        trend.append({
            'date':  d,
            'label': (datetime.now() - timedelta(days=i)).strftime('%d %b'),
            'present':    sum(1 for r in recs if r.get('Status')=='Present'),
            'absent':     sum(1 for r in recs if r.get('Status')=='Absent'),
            'on_duty':    sum(1 for r in recs if r.get('Status')=='On Duty'),
            'leave':      sum(1 for r in recs if r.get('Status')=='Leave'),
            'permission': sum(1 for r in recs if r.get('Status')=='Permission'),
        })

    # Per-student attendance % (last 30 days)
    student_stats = []
    for name in registered_users:   # ← only registered
        total = 0; present = 0
        for i in range(30):
            d = (datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d')
            recs = read_records(d)
            rec  = next((r for r in recs if r['Name']==name), None)
            if rec:
                total += 1
                if rec.get('Status') == 'Present': present += 1
        pct = round((present/total)*100) if total else 0
        photo_path = os.path.join(app.config['UPLOAD_FOLDER'], name, 'photo.jpg')
        student_stats.append({
            'name': name, 'present': present,
            'total': total, 'percentage': pct,
            'has_photo': os.path.exists(photo_path),
            'photo_url': f'/api/face_photo/{name}' if os.path.exists(photo_path) else None
        })

    # All-time totals
    all_dates = get_all_dates_with_data()
    all_time  = {s:0 for s in VALID_STATUSES}
    for d in all_dates:
        for r in read_records(d):
            s = r.get('Status','Present')
            all_time[s] = all_time.get(s,0)+1

    return jsonify({
        'today':         today,
        'today_counts':  today_counts,
        'total_students': len(registered_users),
        'trend':         trend,
        'student_stats': student_stats,
        'all_time':      all_time,
        'total_days':    len(all_dates)
    })

# ─────────────────────────────────────────────────────────────────────────────
# API — EXCEL / PDF DOWNLOAD
# ─────────────────────────────────────────────────────────────────────────────

@app.route('/api/download_excel')
@login_required
def api_download_excel():
    date    = request.args.get('date', datetime.now().strftime('%Y-%m-%d'))
    records = read_records(date)

    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = f"Attendance {date}"

    # ── Styles ──
    header_fill = PatternFill("solid", fgColor="667EEA")
    header_font = Font(bold=True, color="FFFFFF", size=12)
    title_font  = Font(bold=True, size=16, color="2D3748")
    center      = Alignment(horizontal='center', vertical='center')
    thin        = Side(style='thin', color='E2E8F0')
    border      = Border(left=thin, right=thin, top=thin, bottom=thin)

    STATUS_COLORS = {
        'Present':    'C6F6D5', 'Absent':     'FED7D7',
        'On Duty':    'BEE3F8', 'Leave':      'FEEBC8',
        'Permission': 'E9D8FD'
    }

    # ── Title ──
    ws.merge_cells('A1:E1')
    ws['A1'] = f'Smart Attendance System — {date}'
    ws['A1'].font      = title_font
    ws['A1'].alignment = center
    ws['A1'].fill      = PatternFill("solid", fgColor="EEF2FF")
    ws.row_dimensions[1].height = 36

    ws.merge_cells('A2:E2')
    ws['A2'] = f'Generated: {datetime.now().strftime("%d %b %Y %H:%M")}  |  Total Students: {len(registered_users)}'
    ws['A2'].alignment = center
    ws['A2'].font      = Font(size=10, color="718096")
    ws.row_dimensions[2].height = 22

    # ── Headers ──
    headers = ['#', 'Name', 'Date', 'Time', 'Status']
    for col, h in enumerate(headers, 1):
        cell = ws.cell(row=4, column=col, value=h)
        cell.font      = header_font
        cell.fill      = header_fill
        cell.alignment = center
        cell.border    = border
    ws.row_dimensions[4].height = 28

    # ── Data ──
    # Build full list including absent
    marked = {r['Name']:r for r in records}
    all_rows = []
    for name in registered_users:   # ← only registered
        if name in marked:
            r = marked[name]
            all_rows.append([name, r.get('Date',date), r.get('Time','—'), r.get('Status','Present')])
        else:
            all_rows.append([name, date, '—', 'Absent'])

    for i, row in enumerate(all_rows, 1):
        status = row[3]
        color  = STATUS_COLORS.get(status, 'FFFFFF')
        for col, val in enumerate([i]+row, 1):
            cell = ws.cell(row=i+4, column=col, value=val)
            cell.alignment = center
            cell.border    = border
            if col == 5:  # Status column
                cell.fill = PatternFill("solid", fgColor=color)
                cell.font = Font(bold=True)
        ws.row_dimensions[i+4].height = 22

    # ── Summary ──
    summary_row = len(all_rows) + 6
    ws.cell(row=summary_row, column=1, value='Summary').font = Font(bold=True, size=11)
    counts = {s:0 for s in VALID_STATUSES}
    for row in all_rows: counts[row[3]] = counts.get(row[3],0)+1
    for col, (status, count) in enumerate(counts.items(), 1):
        c = ws.cell(row=summary_row+1, column=col, value=f"{status}: {count}")
        c.font = Font(bold=True)
        c.fill = PatternFill("solid", fgColor=STATUS_COLORS.get(status,'FFFFFF'))
        c.alignment = center
        c.border = border

    # ── Column widths ──
    ws.column_dimensions['A'].width = 6
    ws.column_dimensions['B'].width = 20
    ws.column_dimensions['C'].width = 14
    ws.column_dimensions['D'].width = 12
    ws.column_dimensions['E'].width = 16

    buf = io.BytesIO()
    wb.save(buf); buf.seek(0)
    return send_file(buf, as_attachment=True,
                     download_name=f"attendance_{date}.xlsx",
                     mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')


@app.route('/api/download_pdf')
@login_required
def api_download_pdf():
    date    = request.args.get('date', datetime.now().strftime('%Y-%m-%d'))
    records = read_records(date)
    marked  = {r['Name']:r for r in records}

    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=landscape(A4),
                            leftMargin=1.5*cm, rightMargin=1.5*cm,
                            topMargin=2*cm, bottomMargin=2*cm)

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle('title', parent=styles['Title'],
                                 fontSize=18, textColor=colors.HexColor('#2D3748'),
                                 spaceAfter=6)
    sub_style   = ParagraphStyle('sub', parent=styles['Normal'],
                                 fontSize=10, textColor=colors.HexColor('#718096'),
                                 spaceAfter=16)

    STATUS_COLORS_PDF = {
        'Present':    colors.HexColor('#C6F6D5'),
        'Absent':     colors.HexColor('#FED7D7'),
        'On Duty':    colors.HexColor('#BEE3F8'),
        'Leave':      colors.HexColor('#FEEBC8'),
        'Permission': colors.HexColor('#E9D8FD'),
    }

    elements = [
        Paragraph('Smart Attendance System', title_style),
        Paragraph(f'Date: {date}  |  Generated: {datetime.now().strftime("%d %b %Y %H:%M")}  |  Total Students: {len(registered_users)}', sub_style),
    ]

    # Table data
    table_data = [['#', 'Name', 'Date', 'Time', 'Status']]
    row_colors = [colors.HexColor('#667EEA')]  # header

    all_rows = []
    for name in registered_users:   # ← only registered (PDF)
        if name in marked:
            r = marked[name]
            all_rows.append([name, r.get('Date',date), r.get('Time','—'), r.get('Status','Present')])
        else:
            all_rows.append([name, date, '—', 'Absent'])

    for i, row in enumerate(all_rows, 1):
        table_data.append([str(i)] + row)
        row_colors.append(STATUS_COLORS_PDF.get(row[3], colors.white))

    col_widths = [1.5*cm, 5*cm, 3.5*cm, 3*cm, 4*cm]
    t = Table(table_data, colWidths=col_widths, repeatRows=1)

    style_cmds = [
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#667EEA')),
        ('TEXTCOLOR',  (0,0), (-1,0), colors.white),
        ('FONTNAME',   (0,0), (-1,0), 'Helvetica-Bold'),
        ('FONTSIZE',   (0,0), (-1,0), 11),
        ('ALIGN',      (0,0), (-1,-1), 'CENTER'),
        ('VALIGN',     (0,0), (-1,-1), 'MIDDLE'),
        ('ROWHEIGHT',  (0,0), (-1,-1), 22),
        ('GRID',       (0,0), (-1,-1), 0.5, colors.HexColor('#E2E8F0')),
        ('FONTNAME',   (0,1), (-1,-1), 'Helvetica'),
        ('FONTSIZE',   (0,1), (-1,-1), 10),
    ]
    for i, color in enumerate(row_colors[1:], 1):
        style_cmds.append(('BACKGROUND', (0,i), (-1,i), color))
        style_cmds.append(('FONTNAME',   (4,i), (4,i), 'Helvetica-Bold'))

    t.setStyle(TableStyle(style_cmds))
    elements.append(t)

    # Summary
    elements.append(Spacer(1, 0.5*cm))
    counts = {s:0 for s in VALID_STATUSES}
    for row in all_rows: counts[row[3]] = counts.get(row[3],0)+1
    summary_text = '  |  '.join([f"{s}: {c}" for s,c in counts.items()])
    elements.append(Paragraph(f'<b>Summary:</b>  {summary_text}', styles['Normal']))

    doc.build(elements)
    buf.seek(0)
    return send_file(buf, as_attachment=True,
                     download_name=f"attendance_{date}.pdf",
                     mimetype='application/pdf')


@app.route('/api/download_report')
@login_required
def api_download_report():
    date = request.args.get('date', datetime.now().strftime('%Y-%m-%d'))
    csv_file = get_csv_path(date)
    if os.path.exists(csv_file):
        return send_file(csv_file, as_attachment=True,
                         download_name=f"attendance_{date}.csv")
    return jsonify({'error': 'No records for this date'}), 404

# ─────────────────────────────────────────────────────────────────────────────
# API — FACES / ENROLL
# ─────────────────────────────────────────────────────────────────────────────

@app.route('/api/known_faces')
@login_required
def api_known_faces():
    faces = []
    for name in registered_users:
        photo_path = os.path.join(app.config['UPLOAD_FOLDER'], name, 'photo.jpg')
        has_photo  = os.path.exists(photo_path)
        faces.append({'name':name,'image_count':1,'has_photo':has_photo,
                      'photo_url':f'/api/face_photo/{name}' if has_photo else None})
    return jsonify({'faces': faces})


@app.route('/api/face_photo/<name>')
@login_required
def api_face_photo(name):
    name = re.sub(r'[^a-zA-Z0-9 _-]', '', name)
    photo_path = os.path.join(app.config['UPLOAD_FOLDER'], name, 'photo.jpg')
    if os.path.exists(photo_path):
        return send_file(photo_path, mimetype='image/jpeg')
    return jsonify({'error': 'Photo not found'}), 404


@app.route('/api/enroll', methods=['POST'])
@login_required
def api_enroll():
    name       = request.form.get('name','').strip()
    image_file = request.files.get('image')
    if not name:
        return jsonify({'success':False,'message':'Name required'})
    # Must be registered first
    if name not in registered_users:
        return jsonify({'success':False,
                        'message':f'"{name}" is not registered. Register the student first in Admin Panel.'})
    if image_file:
        person_dir = os.path.join(app.config['UPLOAD_FOLDER'], name)
        Path(person_dir).mkdir(parents=True, exist_ok=True)
        image_file.save(os.path.join(person_dir, 'photo.jpg'))
    return jsonify({'success':True,'message':f'Face enrolled for {name} successfully'})


# ─────────────────────────────────────────────────────────────────────────────
# API — STUDENT MANAGEMENT (Admin Panel)
# ─────────────────────────────────────────────────────────────────────────────

@app.route('/api/registered_users')
@login_required
def api_registered_users():
    """Get all registered students with photo and enrollment status."""
    users = []
    for name in registered_users:
        photo_path   = os.path.join(app.config['UPLOAD_FOLDER'], name, 'photo.jpg')
        has_photo    = os.path.exists(photo_path)
        has_encoding = has_photo  # in demo mode, photo = encoding
        users.append({
            'name':         name,
            'has_photo':    has_photo,
            'has_encoding': has_encoding,
            'photo_url':    f'/api/face_photo/{name}' if has_photo else None,
            'enrolled':     has_photo,
            'registered_at': datetime.now().strftime('%Y-%m-%d')  # demo
        })
    return jsonify({'users': users, 'total': len(users)})


@app.route('/api/register_student', methods=['POST'])
@login_required
def api_register_student():
    """Register a new student name (before face enrollment)."""
    data = request.get_json()
    name = data.get('name','').strip()

    if not name:
        return jsonify({'success':False,'message':'Name is required'})
    if not re.match(r'^[a-zA-Z0-9 _-]+$', name):
        return jsonify({'success':False,'message':'Name contains invalid characters'})
    if len(name) > 50:
        return jsonify({'success':False,'message':'Name too long (max 50 characters)'})
    if name in registered_users:
        return jsonify({'success':False,'message':f'"{name}" is already registered'})

    registered_users.append(name)
    save_registered_users(registered_users)
    return jsonify({'success':True,'message':f'"{name}" registered successfully. Now enroll their face.'})


@app.route('/api/delete_student', methods=['POST'])
@login_required
def api_delete_student():
    """Delete a student: remove from registered list, delete photos, optionally delete attendance."""
    data             = request.get_json()
    name             = data.get('name','').strip()
    delete_attendance = data.get('delete_attendance', False)

    if not name:
        return jsonify({'success':False,'message':'Name is required'})
    if name not in registered_users:
        return jsonify({'success':False,'message':f'"{name}" is not registered'})

    deleted_items = []

    # 1. Remove from registered list
    registered_users.remove(name)
    save_registered_users(registered_users)
    deleted_items.append('Removed from registered users list')

    # 2. Delete face photos / dataset folder
    person_dir = os.path.join(app.config['UPLOAD_FOLDER'], name)
    if os.path.exists(person_dir):
        shutil.rmtree(person_dir)
        deleted_items.append('Deleted face photos and dataset')

    # 3. Optionally delete attendance records
    if delete_attendance:
        folder = app.config['ATTENDANCE_FOLDER']
        count  = 0
        for fname in os.listdir(folder):
            if not fname.endswith('.csv'): continue
            fpath   = os.path.join(folder, fname)
            records = []
            with open(fpath, newline='') as f:
                records = list(csv.DictReader(f))
            new_records = [r for r in records if r.get('Name') != name]
            if len(new_records) != len(records):
                with open(fpath, 'w', newline='') as f:
                    w = csv.DictWriter(f, fieldnames=['Name','Date','Time','Status'])
                    w.writeheader(); w.writerows(new_records)
                count += 1
        if count:
            deleted_items.append(f'Deleted attendance records from {count} day(s)')

    return jsonify({
        'success': True,
        'message': f'"{name}" deleted successfully',
        'deleted': deleted_items
    })


@app.route('/api/check_registration')
@login_required
def api_check_registration():
    """Check if a name is registered (used by attendance page)."""
    name = request.args.get('name','').strip()
    is_registered = name in registered_users
    return jsonify({'name':name,'registered':is_registered})

# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────

# ─────────────────────────────────────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────────────────────────────────────

# Fix: Call initialize_app() at module level so gunicorn picks it up
initialize_app()

if __name__ == '__main__':
    creds = load_credentials()
    print("\n" + "="*60)
    print("SMART ATTENDANCE SYSTEM — FULL UPGRADE v2")
    print("="*60)
    if not creds.get('setup_complete'):
        print("⚠️   First run — visit /setup to create admin password")
    else:
        print(f"✅  Login: username = {creds['username']}")
    print("✅  Excel & PDF Report Download")
    print("✅  Live Dashboard with Mini Calendar Sidebar")
    print("✅  Student Registration & Delete")
    print("="*60)
    # Fix 1: Dynamic PORT for cloud (Railway/Render/Heroku)
    port = int(os.environ.get("PORT", 5000))
    print(f"\n🌐  http://localhost:{port}\n")
    # Fix 2: debug=False for production
    app.run(debug=False, host='0.0.0.0', port=port, threaded=True)
