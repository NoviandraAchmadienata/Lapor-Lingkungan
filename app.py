import os
import time
import datetime
import uuid
import sqlite3
from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash, g
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "lapor_lingkungan_secret_key"

# Konfigurasi Upload & Data
UPLOAD_FOLDER = 'static/uploads'
DATA_FOLDER = 'data'
DB_FILE = os.path.join(DATA_FOLDER, 'database.db')

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

for folder in [UPLOAD_FOLDER, DATA_FOLDER]:
    if not os.path.exists(folder):
        os.makedirs(folder)

# --- DATABASE SETUP ---
def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DB_FILE)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def init_db():
    with app.app_context():
        db = get_db()
        cursor = db.cursor()
        
        # Tabel Users
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                name TEXT,
                email TEXT UNIQUE,
                password TEXT,
                role TEXT,
                avatar TEXT,
                rt_rw TEXT
            )
        ''')
        
        # Tabel Reports
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS reports (
                id TEXT PRIMARY KEY,
                user_id TEXT,
                title TEXT,
                description TEXT,
                category TEXT,
                status TEXT,
                rt_rw TEXT,
                image TEXT,
                tanggal TEXT,
                alamat TEXT,
                latitude TEXT,
                longitude TEXT,
                timestamp TEXT,
                created_at INTEGER,
                reject_reason TEXT
            )
        ''')
        
        # Alter table for existing data
        try:
            cursor.execute('ALTER TABLE reports ADD COLUMN reject_reason TEXT')
        except sqlite3.OperationalError:
            pass # Column already exists
            
        # Tabel Comments
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS comments (
                id TEXT PRIMARY KEY,
                report_id TEXT,
                user_id TEXT,
                user_name TEXT,
                user_role TEXT,
                message TEXT,
                created_at INTEGER,
                timestamp TEXT
            )
        ''')
        
        # Tabel Announcements
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS announcements (
                id TEXT PRIMARY KEY,
                title TEXT,
                content TEXT,
                author_id TEXT,
                author_name TEXT,
                created_at INTEGER,
                timestamp TEXT
            )
        ''')
        
        # Tabel Settings
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT
            )
        ''')
        
        # Default data jika kosong
        cursor.execute('SELECT COUNT(*) FROM users')
        if cursor.fetchone()[0] == 0:
            default_users = [
                ("user1", "Irdho Fibra", "admin@lapor.com", "password123", "ADMIN", "https://api.dicebear.com/7.x/avataaars/svg?seed=Irdho", ""),
                ("user2", "Arda Fibra", "arda@lapor.com", "password123", "PENGURUS", "https://api.dicebear.com/7.x/avataaars/svg?seed=Arda", "RT 05 / RW 03"),
                ("user3", "Budi Santoso", "warga@lapor.com", "password123", "WARGA", "https://api.dicebear.com/7.x/avataaars/svg?seed=Budi", "RT 05 / RW 03")
            ]
            cursor.executemany('INSERT INTO users VALUES (?, ?, ?, ?, ?, ?, ?)', default_users)
            
        cursor.execute('SELECT COUNT(*) FROM settings')
        if cursor.fetchone()[0] == 0:
            cursor.execute('INSERT INTO settings (key, value) VALUES (?, ?)', ("running_text", "keputih hari ini terpantau mendung"))
            
        db.commit()

init_db()

def get_system_info():
    db = get_db()
    cur = db.cursor()
    cur.execute('SELECT value FROM settings WHERE key="running_text"')
    row = cur.fetchone()
    return {"running_text": row[0] if row else ""}

@app.route('/')
def index():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if 'user' in session:
        role = session['user'].get('role', 'WARGA')
        if role == 'ADMIN': return redirect(url_for('admin_aduan'))
        elif role == 'PENGURUS': return redirect(url_for('dashboard_pengurus'))
        else: return redirect(url_for('dashboard_warga'))

    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        db = get_db()
        cur = db.cursor()
        cur.execute('SELECT * FROM users WHERE email=? AND password=?', (email, password))
        user_row = cur.fetchone()
        
        if user_row:
            user = dict(user_row)
            session['user'] = user
            role = user.get('role', 'WARGA')
            if role == 'ADMIN': return redirect(url_for('admin_aduan'))
            elif role == 'PENGURUS': return redirect(url_for('dashboard_pengurus'))
            else: return redirect(url_for('dashboard_warga'))
        else:
            flash('Email atau password salah.', 'error')

    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form.get('name')
        email = request.form.get('email')
        password = request.form.get('password')
        
        db = get_db()
        cur = db.cursor()
        cur.execute('SELECT * FROM users WHERE email=?', (email,))
        if cur.fetchone():
            flash('Email sudah terdaftar.', 'error')
            return redirect(url_for('register'))
            
        user_id = f"user{int(time.time())}_{str(uuid.uuid4())[:4]}"
        avatar = f"https://api.dicebear.com/7.x/avataaars/svg?seed={email}"
        new_user = {
            "id": user_id,
            "name": name,
            "email": email,
            "password": password,
            "role": "WARGA",
            "avatar": avatar,
            "rt_rw": "RT 00 / RW 00"
        }
        
        cur.execute('INSERT INTO users VALUES (?, ?, ?, ?, ?, ?, ?)', 
                   (user_id, name, email, password, "WARGA", avatar, "RT 00 / RW 00"))
        db.commit()
        
        session['user'] = new_user
        flash('Registrasi berhasil!', 'success')
        return redirect(url_for('dashboard_warga'))
        
    return render_template('register.html')

@app.route('/guest')
def guest_login():
    guest_id = f"guest_{str(uuid.uuid4())[:8]}"
    guest_user = {
        "id": guest_id,
        "name": "Tamu (Guest)",
        "email": f"{guest_id}@lapor.com",
        "role": "WARGA",
        "avatar": f"https://api.dicebear.com/7.x/avataaars/svg?seed={guest_id}",
        "rt_rw": "Guest Area"
    }
    session['user'] = guest_user
    flash('Berhasil masuk sebagai Tamu!', 'success')
    return redirect(url_for('dashboard_warga'))

@app.route('/logout')
def logout():
    session.pop('user', None)
    return redirect(url_for('login'))

# --- DASHBOARD ROUTES ---
@app.route('/admin')
def admin_route():
    return redirect(url_for('admin_aduan'))

@app.route('/admin/pengguna')
def admin_pengguna():
    if 'user' not in session or session['user'].get('role', '').upper() != 'ADMIN': return redirect(url_for('login'))
    db = get_db()
    cur = db.cursor()
    cur.execute('SELECT * FROM users')
    users = [dict(r) for r in cur.fetchall()]
    return render_template('admin_pengguna.html', users=users, active_tab='pengguna', info=get_system_info())

@app.route('/admin/aduan')
def admin_aduan():
    if 'user' not in session or session['user'].get('role', '').upper() != 'ADMIN': return redirect(url_for('login'))
    db = get_db()
    cur = db.cursor()
    cur.execute('SELECT * FROM reports ORDER BY created_at DESC')
    reports = [dict(r) for r in cur.fetchall()]
    
    # Send current time for SLA calculation on frontend or we could compute on backend
    return render_template('admin_aduan.html', reports=reports, active_tab='aduan', info=get_system_info(), current_time=int(time.time()))

@app.route('/pengurus')
def dashboard_pengurus():
    if 'user' not in session or session['user'].get('role', '').upper() != 'PENGURUS': return redirect(url_for('login'))
    
    db = get_db()
    cur = db.cursor()
    cur.execute('SELECT * FROM reports ORDER BY created_at DESC')
    reports = [dict(r) for r in cur.fetchall()]
    
    cur.execute('SELECT * FROM announcements ORDER BY created_at DESC')
    announcements = [dict(r) for r in cur.fetchall()]
    
    stats = {
        'masuk': len([r for r in reports if r['status'] == 'MENUNGGU']),
        'proses': len([r for r in reports if r['status'] in ['VALIDASI', 'DIPROSES']]),
        'tuntas': len([r for r in reports if r['status'] == 'SELESAI'])
    }
    return render_template('dashboard_pengurus.html', reports=reports, stats=stats, announcements=announcements, info=get_system_info(), current_time=int(time.time()))

@app.route('/warga')
def dashboard_warga():
    if 'user' not in session or session['user'].get('role', '').upper() != 'WARGA': return redirect(url_for('login'))
    user = session['user']
    
    db = get_db()
    cur = db.cursor()
    cur.execute('SELECT * FROM reports WHERE user_id=? ORDER BY created_at DESC', (user['id'],))
    user_reports = [dict(r) for r in cur.fetchall()]

    cur.execute('SELECT * FROM announcements ORDER BY created_at DESC')
    announcements = [dict(r) for r in cur.fetchall()]

    stats = {
        'total': len(user_reports),
        'menunggu': len([r for r in user_reports if r['status'] == 'MENUNGGU']),
        'proses': len([r for r in user_reports if r['status'] in ['VALIDASI', 'DIPROSES']]),
        'tuntas': len([r for r in user_reports if r['status'] == 'SELESAI'])
    }
    return render_template('dashboard_warga.html', reports=user_reports, stats=stats, announcements=announcements, user=user, info=get_system_info())

@app.route('/profile')
def profile():
    if 'user' not in session: return redirect(url_for('login'))
    
    db = get_db()
    cur = db.cursor()
    cur.execute('SELECT * FROM users WHERE id=?', (session['user']['id'],))
    user_row = cur.fetchone()
    if not user_row: return redirect(url_for('logout'))
    
    return render_template('profile.html', user=dict(user_row), info=get_system_info())

# --- API ---
@app.route('/api/kirim-aduan', methods=['POST'])
@app.route('/api/tambah-laporan', methods=['POST'])
def tambah_laporan():
    if 'user' not in session: return jsonify({"success": False, "message": "Unauthorized"}), 401
    
    title = request.form.get('title')
    description = request.form.get('description')
    category = request.form.get('category', 'UMUM').upper()
    
    # Auto-categorization (Sprint 2)
    if category == 'UMUM':
        text_to_check = (str(title) + " " + str(description)).lower()
        infra_keywords = ['jalan', 'lampu', 'selokan', 'air', 'lubang', 'jembatan', 'infrastruktur', 'aspal', 'bocor', 'tiang', 'paving']
        security_keywords = ['maling', 'curi', 'hilang', 'keamanan', 'rampok', 'begal', 'mabuk', 'berkelahi', 'susup', 'narkoba']
        
        if any(kw in text_to_check for kw in security_keywords):
            category = 'KEAMANAN'
        elif any(kw in text_to_check for kw in infra_keywords):
            category = 'INFRASTRUKTUR'
    alamat = request.form.get('alamat', '')
    latitude = request.form.get('latitude', '')
    longitude = request.form.get('longitude', '')
    
    image_filename = None
    if 'photo' in request.files:
        file = request.files['photo']
        if file and file.filename != '':
            filename = secure_filename(file.filename)
            filename = f"{int(time.time())}_{filename}"
            file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
            image_filename = filename
    
    now = datetime.datetime.now()
    created_at = int(time.time())
    report_id = f"rep_{created_at}_{str(uuid.uuid4())[:4]}"
    
    db = get_db()
    cur = db.cursor()
    cur.execute('''
        INSERT INTO reports (id, user_id, title, description, category, status, rt_rw, image, tanggal, alamat, latitude, longitude, timestamp, created_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (report_id, session['user']['id'], title, description, category, 'MENUNGGU', session['user'].get('rt_rw', ''), image_filename, now.strftime("%Y-%m-%d"), alamat, latitude, longitude, now.strftime("%d %b %Y, %H:%M"), created_at))
    db.commit()
    
    return jsonify({"success": True})

@app.route('/api/system/update_news', methods=['POST'])
def update_news():
    if 'user' not in session: return jsonify({"success": False}), 401
    data = request.json
    db = get_db()
    cur = db.cursor()
    cur.execute('UPDATE settings SET value=? WHERE key="running_text"', (data.get('text'),))
    db.commit()
    return jsonify({"success": True})

@app.route('/api/report/update_status', methods=['POST'])
def update_status():
    if 'user' not in session: return jsonify({"success": False}), 401
    data = request.json
    report_id = data.get('id')
    new_status = data.get('status')
    
    db = get_db()
    cur = db.cursor()
    cur.execute('UPDATE reports SET status=? WHERE id=?', (new_status, report_id))
    db.commit()
    return jsonify({"success": True})

@app.route('/api/report/delete', methods=['POST'])
def delete_report():
    if 'user' not in session: return jsonify({"success": False}), 401
    data = request.json
    report_id = data.get('id')
    
    db = get_db()
    cur = db.cursor()
    cur.execute('DELETE FROM reports WHERE id=?', (report_id,))
    db.commit()
    
    return jsonify({"success": True})

@app.route('/api/report/reject', methods=['POST'])
def reject_report():
    if 'user' not in session or session['user'].get('role', '').upper() != 'PENGURUS': return jsonify({"success": False}), 401
    data = request.json
    report_id = data.get('id')
    reason = data.get('reason', '')
    
    db = get_db()
    cur = db.cursor()
    cur.execute('UPDATE reports SET status=?, reject_reason=? WHERE id=?', ('DITOLAK', reason, report_id))
    db.commit()
    return jsonify({"success": True})

@app.route('/api/comments/get', methods=['GET'])
def get_comments():
    if 'user' not in session: return jsonify({"success": False}), 401
    report_id = request.args.get('report_id')
    db = get_db()
    cur = db.cursor()
    cur.execute('SELECT * FROM comments WHERE report_id=? ORDER BY created_at ASC', (report_id,))
    comments = [dict(r) for r in cur.fetchall()]
    return jsonify({"success": True, "comments": comments})

@app.route('/api/comments/add', methods=['POST'])
def add_comment():
    if 'user' not in session: return jsonify({"success": False}), 401
    data = request.json
    report_id = data.get('report_id')
    message = data.get('message')
    
    now = datetime.datetime.now()
    created_at = int(time.time())
    comment_id = f"com_{created_at}_{str(uuid.uuid4())[:4]}"
    
    db = get_db()
    cur = db.cursor()
    cur.execute('''
        INSERT INTO comments (id, report_id, user_id, user_name, user_role, message, created_at, timestamp)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (comment_id, report_id, session['user']['id'], session['user']['name'], session['user']['role'], message, created_at, now.strftime("%d %b %Y, %H:%M")))
    db.commit()
    return jsonify({"success": True})

@app.route('/api/announcements/add', methods=['POST'])
def add_announcement():
    if 'user' not in session or session['user'].get('role', '').upper() != 'PENGURUS': return jsonify({"success": False}), 401
    data = request.json
    title = data.get('title')
    content = data.get('content')
    
    now = datetime.datetime.now()
    created_at = int(time.time())
    ann_id = f"ann_{created_at}_{str(uuid.uuid4())[:4]}"
    
    db = get_db()
    cur = db.cursor()
    cur.execute('''
        INSERT INTO announcements (id, title, content, author_id, author_name, created_at, timestamp)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (ann_id, title, content, session['user']['id'], session['user']['name'], created_at, now.strftime("%d %b %Y, %H:%M")))
    db.commit()
    return jsonify({"success": True})

@app.route('/api/profile/update', methods=['POST'])
def update_profile():
    if 'user' not in session: return jsonify({"success": False}), 401
    data = request.json
    
    db = get_db()
    cur = db.cursor()
    
    # Update current user session after changing in DB
    updates = []
    params = []
    
    if data.get('name'):
        updates.append("name=?")
        params.append(data['name'])
    if data.get('password'):
        updates.append("password=?")
        params.append(data['password'])
    if data.get('rt_rw'):
        updates.append("rt_rw=?")
        params.append(data['rt_rw'])
        
    if not updates:
        return jsonify({"success": True})
        
    params.append(session['user']['id'])
    
    query = f"UPDATE users SET {', '.join(updates)} WHERE id=?"
    cur.execute(query, params)
    db.commit()
    
    # Reload user in session
    cur.execute('SELECT * FROM users WHERE id=?', (session['user']['id'],))
    updated_user = dict(cur.fetchone())
    session['user'] = updated_user
    
    return jsonify({"success": True})

@app.route('/api/users/add', methods=['POST'])
def add_user():
    if 'user' not in session or session['user'].get('role', '').upper() != 'ADMIN': return jsonify({"success": False}), 401
    data = request.json
    
    db = get_db()
    cur = db.cursor()
    
    email = data.get('email')
    cur.execute('SELECT * FROM users WHERE email=?', (email,))
    if cur.fetchone():
        return jsonify({"success": False, "message": "Email sudah terdaftar."})
        
    user_id = f"user{int(time.time())}_{str(uuid.uuid4())[:4]}"
    avatar = f"https://api.dicebear.com/7.x/avataaars/svg?seed={email}"
    
    cur.execute('INSERT INTO users (id, name, email, password, role, avatar, rt_rw) VALUES (?, ?, ?, ?, ?, ?, ?)', 
               (user_id, data.get('name'), email, data.get('password'), data.get('role'), avatar, data.get('rt_rw', '')))
    db.commit()
    
    return jsonify({"success": True})

@app.route('/api/users/delete', methods=['POST'])
def delete_user():
    if 'user' not in session or session['user'].get('role', '').upper() != 'ADMIN': return jsonify({"success": False}), 401
    data = request.json
    target_id = data.get('id')
    
    if target_id == session['user']['id']:
        return jsonify({"success": False, "message": "Tidak bisa menghapus diri sendiri."})
        
    db = get_db()
    cur = db.cursor()
    cur.execute('DELETE FROM users WHERE id=?', (target_id,))
    db.commit()
    
    return jsonify({"success": True})

if __name__ == '__main__':
    app.run(debug=True, port=8080)
