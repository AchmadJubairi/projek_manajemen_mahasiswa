"""
APLIKASI MANAJEMEN DATA MAHASISWA
Dengan Login, Register, Dark Mode, dan Dropdown Jurusan
"""

from flask import Flask, render_template, request, redirect, url_for, flash, session
import json
import os
import re
from datetime import datetime
from functools import wraps

app = Flask(__name__)
app.secret_key = 'rahasia123456789'

# ============================================================
# DAFTAR JURUSAN VALID
# ============================================================

JURUSAN_VALID = [
    'Teknik Informatika',
    'Sistem Informasi',
    'Teknik Elektro',
    'Teknik Mesin',
    'Teknik Sipil',
    'Teknik Industri',
    'Teknik Kimia',
    'Arsitektur',
    'Manajemen',
    'Akuntansi',
    'Ekonomi',
    'Hukum',
    'Psikologi',
    'Kedokteran',
    'Farmasi',
    'Pendidikan',
    'Bahasa Inggris',
    'Desain Komunikasi Visual',
    'Ilmu Komunikasi',
    'Hubungan Internasional'
]

# ============================================================
# DATABASE USER
# ============================================================

USER_FILE = "users.json"

def load_users():
    if os.path.exists(USER_FILE):
        try:
            with open(USER_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_users(users):
    with open(USER_FILE, 'w', encoding='utf-8') as f:
        json.dump(users, f, indent=2, ensure_ascii=False)

users = load_users()
if not users:
    users = {
        "admin": {
            "password": "admin123",
            "nama": "Administrator",
            "tanggal_daftar": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
    }
    save_users(users)

# ============================================================
# DATABASE MAHASISWA
# ============================================================

DATA_FILE = "data_mahasiswa.json"
mahasiswa_list = []
id_counter = 0

def load_data():
    global mahasiswa_list, id_counter
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                data = json.load(f)
                mahasiswa_list = data
                if data:
                    id_counter = max([m['id'] for m in data])
        except:
            mahasiswa_list = []
            id_counter = 0
    else:
        mahasiswa_list = []
        id_counter = 0

def save_data():
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(mahasiswa_list, f, indent=2, ensure_ascii=False)

load_data()

# ============================================================
# DECORATOR LOGIN
# ============================================================

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'username' not in session:
            flash('⚠️ Silakan login terlebih dahulu!', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

# ============================================================
# ROUTE LOGIN & REGISTER
# ============================================================

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        
        if not username or not password:
            flash('❌ Username dan password harus diisi!', 'danger')
            return render_template('login.html')
        
        users = load_users()
        
        if username in users and users[username]['password'] == password:
            session['username'] = username
            session['nama'] = users[username]['nama']
            flash(f'✅ Selamat datang, {users[username]["nama"]}!', 'success')
            return redirect(url_for('index'))
        else:
            flash('❌ Username atau password salah!', 'danger')
            return render_template('login.html')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        confirm_password = request.form.get('confirm_password', '').strip()
        nama = request.form.get('nama', '').strip()
        
        if not username or len(username) < 3:
            flash('❌ Username minimal 3 karakter!', 'danger')
            return render_template('register.html')
        
        if not re.match(r'^[a-zA-Z0-9_]+$', username):
            flash('❌ Username hanya boleh huruf, angka, dan underscore!', 'danger')
            return render_template('register.html')
        
        if not password or len(password) < 4:
            flash('❌ Password minimal 4 karakter!', 'danger')
            return render_template('register.html')
        
        if password != confirm_password:
            flash('❌ Password dan konfirmasi password tidak cocok!', 'danger')
            return render_template('register.html')
        
        if not nama or len(nama) < 2:
            flash('❌ Nama minimal 2 karakter!', 'danger')
            return render_template('register.html')
        
        users = load_users()
        
        if username in users:
            flash('❌ Username sudah terdaftar!', 'danger')
            return render_template('register.html')
        
        users[username] = {
            'password': password,
            'nama': nama.strip().title(),
            'tanggal_daftar': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        save_users(users)
        
        flash(f'✅ Registrasi berhasil! Silakan login, {nama}.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('👋 Anda telah logout!', 'info')
    return redirect(url_for('login'))

# ============================================================
# VALIDASI
# ============================================================

def validate_nama(nama):
    if not nama or len(nama.strip()) < 2:
        return False, "Nama minimal 2 karakter"
    if len(nama) > 50:
        return False, "Nama maksimal 50 karakter"
    if not re.match(r'^[a-zA-Z\s]+$', nama):
        return False, "Nama hanya boleh huruf dan spasi"
    return True, ""

def validate_nim(nim):
    if not nim:
        return False, "NIM tidak boleh kosong"
    if len(nim) < 8:
        return False, "NIM minimal 8 karakter"
    if not re.match(r'^[A-Za-z0-9]+$', nim):
        return False, "NIM hanya boleh huruf dan angka"
    return True, ""

def validate_umur(umur):
    try:
        u = int(umur)
        if u < 0 or u > 150:
            return False, "Umur harus 0-150 tahun"
        return True, ""
    except:
        return False, "Umur harus angka"

def validate_jurusan(jurusan):
    if not jurusan or len(jurusan.strip()) < 2:
        return False, "Jurusan minimal 2 karakter"
    if jurusan not in JURUSAN_VALID:
        return False, f"Jurusan '{jurusan}' tidak terdaftar dalam sistem"
    return True, ""

def validate_ipk(ipk):
    try:
        i = float(ipk)
        if i < 0.0 or i > 4.0:
            return False, "IPK harus 0.0 - 4.0"
        return True, ""
    except:
        return False, "IPK harus angka"

# ============================================================
# CRUD MAHASISWA
# ============================================================

def tambah_mahasiswa(nama, umur, nim, jurusan, ipk):
    global id_counter
    
    valid, msg = validate_nama(nama)
    if not valid: return False, msg
    valid, msg = validate_umur(umur)
    if not valid: return False, msg
    valid, msg = validate_nim(nim)
    if not valid: return False, msg
    valid, msg = validate_jurusan(jurusan)
    if not valid: return False, msg
    valid, msg = validate_ipk(ipk)
    if not valid: return False, msg
    
    for m in mahasiswa_list:
        if m['nim'] == nim.upper():
            return False, f"NIM {nim} sudah terdaftar!"
    
    id_counter += 1
    data = {
        'id': id_counter,
        'nama': nama.strip().title(),
        'umur': int(umur),
        'nim': nim.upper(),
        'jurusan': jurusan.strip().title(),
        'ipk': round(float(ipk), 2),
        'tanggal_daftar': datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    mahasiswa_list.append(data)
    save_data()
    return True, "Data berhasil ditambahkan!"

def get_all_mahasiswa():
    return mahasiswa_list

def get_mahasiswa_by_id(id):
    for m in mahasiswa_list:
        if m['id'] == id:
            return m
    return None

def update_mahasiswa(id, nama, umur, nim, jurusan, ipk):
    mhs = get_mahasiswa_by_id(id)
    if not mhs:
        return False, f"ID {id} tidak ditemukan!"
    
    if nama:
        valid, msg = validate_nama(nama)
        if not valid: return False, msg
        mhs['nama'] = nama.strip().title()
    
    if umur:
        valid, msg = validate_umur(umur)
        if not valid: return False, msg
        mhs['umur'] = int(umur)
    
    if nim:
        valid, msg = validate_nim(nim)
        if not valid: return False, msg
        for m in mahasiswa_list:
            if m['id'] != id and m['nim'] == nim.upper():
                return False, f"NIM {nim} sudah terdaftar!"
        mhs['nim'] = nim.upper()
    
    if jurusan:
        valid, msg = validate_jurusan(jurusan)
        if not valid: return False, msg
        mhs['jurusan'] = jurusan.strip().title()
    
    if ipk:
        valid, msg = validate_ipk(ipk)
        if not valid: return False, msg
        mhs['ipk'] = round(float(ipk), 2)
    
    save_data()
    return True, "Data berhasil diupdate!"

def hapus_mahasiswa(id):
    mhs = get_mahasiswa_by_id(id)
    if not mhs:
        return False, f"ID {id} tidak ditemukan!"
    
    mahasiswa_list.remove(mhs)
    save_data()
    return True, "Data berhasil dihapus!"

# ============================================================
# PENCARIAN
# ============================================================

def cari_by_nama(nama):
    hasil = []
    nama_lower = nama.lower()
    for m in mahasiswa_list:
        if nama_lower in m['nama'].lower():
            hasil.append(m)
    return hasil

def cari_by_nim(nim):
    nim_upper = nim.upper()
    for m in mahasiswa_list:
        if m['nim'] == nim_upper:
            return m
    return None

def cari_by_jurusan(jurusan):
    hasil = []
    jurusan_lower = jurusan.lower()
    for m in mahasiswa_list:
        if jurusan_lower in m['jurusan'].lower():
            hasil.append(m)
    return hasil

def cari_by_ipk(ipk):
    sorted_data = sorted(mahasiswa_list, key=lambda x: x['ipk'])
    hasil = []
    left, right = 0, len(sorted_data) - 1
    first_index = -1
    
    while left <= right:
        mid = (left + right) // 2
        if abs(sorted_data[mid]['ipk'] - ipk) < 0.001:
            first_index = mid
            break
        elif sorted_data[mid]['ipk'] < ipk:
            left = mid + 1
        else:
            right = mid - 1
    
    if first_index != -1:
        idx = first_index
        while idx >= 0 and abs(sorted_data[idx]['ipk'] - ipk) < 0.001:
            hasil.append(sorted_data[idx])
            idx -= 1
        idx = first_index + 1
        while idx < len(sorted_data) and abs(sorted_data[idx]['ipk'] - ipk) < 0.001:
            hasil.append(sorted_data[idx])
            idx += 1
    
    return hasil

# ============================================================
# PENGURUTAN (SORTING)
# ============================================================

def sort_by_nama_bubble():
    if len(mahasiswa_list) <= 1:
        return mahasiswa_list.copy()
    
    data = mahasiswa_list.copy()
    n = len(data)
    for i in range(n):
        swapped = False
        for j in range(0, n - i - 1):
            if data[j]['nama'].lower() > data[j+1]['nama'].lower():
                data[j], data[j+1] = data[j+1], data[j]
                swapped = True
        if not swapped:
            break
    return data

def sort_by_nim_insertion():
    if len(mahasiswa_list) <= 1:
        return mahasiswa_list.copy()
    
    data = mahasiswa_list.copy()
    for i in range(1, len(data)):
        key = data[i]
        j = i - 1
        while j >= 0 and data[j]['nim'] > key['nim']:
            data[j+1] = data[j]
            j -= 1
        data[j+1] = key
    return data

def sort_by_ipk_selection():
    if len(mahasiswa_list) <= 1:
        return mahasiswa_list.copy()
    
    data = mahasiswa_list.copy()
    n = len(data)
    for i in range(n):
        min_idx = i
        for j in range(i+1, n):
            if data[j]['ipk'] < data[min_idx]['ipk']:
                min_idx = j
        if min_idx != i:
            data[i], data[min_idx] = data[min_idx], data[i]
    return data

def sort_by_id_merge():
    def merge_sort(arr):
        if len(arr) <= 1:
            return arr
        mid = len(arr) // 2
        left = merge_sort(arr[:mid])
        right = merge_sort(arr[mid:])
        return merge(left, right)
    
    def merge(left, right):
        result = []
        i = j = 0
        while i < len(left) and j < len(right):
            if left[i]['id'] <= right[j]['id']:
                result.append(left[i])
                i += 1
            else:
                result.append(right[j])
                j += 1
        result.extend(left[i:])
        result.extend(right[j:])
        return result
    
    return merge_sort(mahasiswa_list.copy())

def sort_by_jurusan_shell():
    if len(mahasiswa_list) <= 1:
        return mahasiswa_list.copy()
    
    data = mahasiswa_list.copy()
    n = len(data)
    gap = n // 2
    
    while gap > 0:
        for i in range(gap, n):
            temp = data[i]
            j = i
            while j >= gap and data[j-gap]['jurusan'].lower() > temp['jurusan'].lower():
                data[j] = data[j-gap]
                j -= gap
            data[j] = temp
        gap //= 2
    
    return data

def get_statistik():
    if not mahasiswa_list:
        return {'total': 0}
    
    ipk_list = [m['ipk'] for m in mahasiswa_list]
    jurusan_list = [m['jurusan'] for m in mahasiswa_list]
    
    return {
        'total': len(mahasiswa_list),
        'rata_rata_ipk': sum(ipk_list) / len(ipk_list),
        'ipk_tertinggi': max(ipk_list),
        'ipk_terendah': min(ipk_list),
        'jumlah_jurusan': len(set(jurusan_list)),
        'jurusan_terbanyak': max(set(jurusan_list), key=jurusan_list.count)
    }

# ============================================================
# ROUTE FLASK
# ============================================================

@app.route('/')
@login_required
def index():
    stat = get_statistik()
    return render_template('index.html', stat=stat, total=len(mahasiswa_list))

@app.route('/tambah', methods=['GET', 'POST'])
@login_required
def tambah():
    if request.method == 'POST':
        nama = request.form.get('nama', '').strip()
        umur = request.form.get('umur', '')
        nim = request.form.get('nim', '').strip()
        jurusan = request.form.get('jurusan', '').strip()
        ipk = request.form.get('ipk', '')
        
        success, msg = tambah_mahasiswa(nama, umur, nim, jurusan, ipk)
        
        if success:
            flash(f'✅ {msg}', 'success')
            return redirect(url_for('daftar'))
        else:
            flash(f'❌ {msg}', 'danger')
            return render_template('tambah.html')
    
    return render_template('tambah.html')

@app.route('/daftar')
@login_required
def daftar():
    data = get_all_mahasiswa()
    return render_template('daftar.html', data=data)

@app.route('/update/<int:id>', methods=['GET', 'POST'])
@login_required
def update(id):
    if request.method == 'POST':
        nama = request.form.get('nama', '').strip()
        umur = request.form.get('umur', '')
        nim = request.form.get('nim', '').strip()
        jurusan = request.form.get('jurusan', '').strip()
        ipk = request.form.get('ipk', '')
        
        success, msg = update_mahasiswa(id, nama, umur, nim, jurusan, ipk)
        
        if success:
            flash(f'✅ {msg}', 'success')
            return redirect(url_for('daftar'))
        else:
            flash(f'❌ {msg}', 'danger')
            return redirect(url_for('update', id=id))
    
    data = get_mahasiswa_by_id(id)
    if not data:
        flash(f'❌ Data dengan ID {id} tidak ditemukan!', 'danger')
        return redirect(url_for('daftar'))
    
    return render_template('update.html', data=data)

@app.route('/hapus/<int:id>')
@login_required
def hapus(id):
    success, msg = hapus_mahasiswa(id)
    flash(f'✅ {msg}' if success else f'❌ {msg}', 'success' if success else 'danger')
    return redirect(url_for('daftar'))

@app.route('/cari', methods=['GET', 'POST'])
@login_required
def cari():
    hasil = []
    metode = ''
    keyword = ''
    total = 0
    
    if request.method == 'POST':
        metode = request.form.get('metode', '')
        keyword = request.form.get('keyword', '').strip()
        
        if not keyword:
            flash('⚠️ Masukkan kata kunci!', 'warning')
            return render_template('cari.html', hasil=hasil, metode=metode, keyword=keyword)
        
        if metode == 'nama':
            hasil = cari_by_nama(keyword)
        elif metode == 'nim':
            data = cari_by_nim(keyword)
            hasil = [data] if data else []
        elif metode == 'jurusan':
            hasil = cari_by_jurusan(keyword)
        elif metode == 'ipk':
            try:
                ipk = float(keyword)
                hasil = cari_by_ipk(ipk)
            except:
                flash('❌ IPK harus angka!', 'danger')
                return render_template('cari.html', hasil=hasil, metode=metode, keyword=keyword)
        else:
            flash('❌ Metode tidak valid!', 'danger')
            return render_template('cari.html')
        
        total = len(hasil)
        
        if not hasil:
            flash('🔍 Data tidak ditemukan!', 'info')
    
    return render_template('cari.html', hasil=hasil, metode=metode, keyword=keyword, total=total)

@app.route('/sorting')
@login_required
def sorting():
    metode = request.args.get('metode', '')
    hasil = []
    nama_metode = ''
    
    if metode == '1':
        hasil = sort_by_nama_bubble()
        nama_metode = 'Bubble Sort (Nama)'
    elif metode == '2':
        hasil = sort_by_nim_insertion()
        nama_metode = 'Insertion Sort (NIM)'
    elif metode == '3':
        hasil = sort_by_ipk_selection()
        nama_metode = 'Selection Sort (IPK)'
    elif metode == '4':
        hasil = sort_by_id_merge()
        nama_metode = 'Merge Sort (ID)'
    elif metode == '5':
        hasil = sort_by_jurusan_shell()
        nama_metode = 'Shell Sort (Jurusan)'
    
    return render_template('sorting.html', hasil=hasil, nama_metode=nama_metode, total=len(hasil))

@app.route('/statistik')
@login_required
def statistik():
    stat = get_statistik()
    return render_template('statistik.html', stat=stat)

# ============================================================
# RUN APLIKASI
# ============================================================

if __name__ == '__main__':
    print("="*60)
    print("📚 APLIKASI MANAJEMEN DATA MAHASISWA")
    print("👤 Login: admin / admin123")
    print("🌐 Website: http://127.0.0.1:5000")
    print("="*60)
    app.run(debug=True, host='0.0.0.0', port=5000)