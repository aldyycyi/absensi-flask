from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import gspread
from oauth2client.service_account import ServiceAccountCredentials
import os
import json
import hashlib

app = Flask(__name__)
CORS(app) # Enable CORS for all routes

# Google Sheets configuration
GOOGLE_SHEETS_CREDENTIALS_PATH = 'credentials.json' # Assuming credentials.json is in the same directory as app.py
GOOGLE_SHEET_ID = '1CoqqUd4DzKk3A-Macgz2JGrNHfCNRcQET-ywwauQccs' # Your Google Sheet ID

# --- Karyawan JSON Logic (Migrasi dari PHP) ---
KARYAWAN_JSON_PATH = os.path.join(os.path.dirname(__file__), 'data', 'karyawan.json')
KARYAWAN_PIN_SALT = "phm_hotel_secure_salt_1CoqqUd4DzKk3A-Macgz2JGrNHfCNRcQET-ywwauQccs"

def hash_pin(pin):
    return hashlib.sha256((pin + KARYAWAN_PIN_SALT).encode('utf-8')).hexdigest()

@app.route('/api/karyawan', methods=['GET'])
def get_karyawan():
    if not os.path.exists(KARYAWAN_JSON_PATH):
        return jsonify({'status': 'error', 'message': 'Data karyawan tidak ditemukan'}), 404
    with open(KARYAWAN_JSON_PATH, 'r', encoding='utf-8') as f:
        employees = json.load(f)
    filtered = [
        {
            'id': emp.get('id'),
            'nama': emp.get('nama'),
            'departemen': emp.get('departemen'),
            'email': emp.get('email'),
            'created_at': emp.get('created_at')
        }
        for emp in employees
    ]
    return jsonify({'status': 'success', 'data': filtered})

@app.route('/api/karyawan', methods=['POST'])
def login_karyawan():
    if not os.path.exists(KARYAWAN_JSON_PATH):
        return jsonify({'status': 'error', 'message': 'Data karyawan tidak ditemukan'}), 404
    data = request.get_json()
    if not data or 'pin' not in data:
        return jsonify({'status': 'error', 'message': 'PIN tidak diberikan'}), 400
    pin = str(data['pin'])
    with open(KARYAWAN_JSON_PATH, 'r', encoding='utf-8') as f:
        employees = json.load(f)
    hashed_pin = hash_pin(pin)
    for emp in employees:
        if emp.get('pin_hash') == hashed_pin:
            return jsonify({
                'status': 'success',
                'data': {
                    'nama': emp.get('nama'),
                    'departemen': emp.get('departemen'),
                    'email': emp.get('email')
                }
            })
    return jsonify({'status': 'error', 'message': 'PIN tidak valid'}), 401

# --- END Karyawan JSON Logic ---

def get_employee_data_from_sheet():
    try:
        scope = ['https://spreadsheets.google.com/feeds', 'https://www.googleapis.com/auth/drive']
        creds = ServiceAccountCredentials.from_json_keyfile_name(GOOGLE_SHEETS_CREDENTIALS_PATH, scope)
        client = gspread.authorize(creds)
        
        sheet = client.open_by_key(GOOGLE_SHEET_ID).sheet1 # Assuming data is in the first sheet
        
        # Get all records as a list of dictionaries
        list_of_dicts = sheet.get_all_records()
        
        employees_data = []
        for row in list_of_dicts:
            # Adjusted for your sheet: 'nama' is the name column, 'pin' is the PIN column
            if 'nama' in row and 'pin' in row:
                employees_data.append({
                    "name": row['nama'],
                    "pin": str(row['pin']), # Ensure PIN is treated as string
                    "departemen": row.get('departemen', ''),
                    "email": row.get('email', '')
                })
        print(f"Successfully loaded {len(employees_data)} employees from Google Sheet.")
        return employees_data
    except Exception as e:
        print(f"Error loading employee data from Google Sheet: {e}")
        return []

# Load employees data once at startup, or implement a refresh mechanism if needed
employees = get_employee_data_from_sheet()

@app.route('/api/employees', methods=['GET'])
def get_all_employees():
    # Refresh data on each request for simplicity, or implement caching
    global employees
    employees = get_employee_data_from_sheet()
    return jsonify(employees)

@app.route('/api/login', methods=['POST'])
def login():
    try:
        employees = get_employee_data_from_sheet()  # Ambil data terbaru setiap request
        data = request.get_json()
        if not data:
            print("Login Error: No JSON data received.")
            return jsonify({"status": "error", "message": "No JSON data received"}), 400
        pin = str(data.get('pin', '')).strip()
        if not pin:
            print("Login Error: PIN not found in JSON data.")
            return jsonify({"status": "error", "message": "PIN not provided"}), 400
        
        print(f"Attempting login with PIN: {pin}")
        for employee in employees:
            pin_sheet = str(employee['pin']).strip()
            print(f"[DEBUG] Cek PIN: input={pin} | sheet={pin_sheet} | name={employee['name']}")
            if pin_sheet == pin:
                print(f"Login successful for employee: {employee['name']}")
                return jsonify({"status": "success", "employee": employee})
        print(f"Login failed: Invalid PIN {pin}")
        return jsonify({"status": "error", "message": "Invalid PIN"}), 401
    except Exception as e:
        print(f"Login Error: {e}")
        return jsonify({"status": "error", "message": f"Internal server error: {e}"}), 500

@app.route('/api/rekap_cuti', methods=['POST'])
def rekap_cuti():
    try:
        data = request.get_json()
        print("[DEBUG] Data request diterima:", data)
        nama = data.get('nama', None)
        all_data = data.get('all', False)

        # Daftar nama yang boleh lihat semua data rekap cuti
        superusers = [
            'Ardian Pratama',
            'Agung Firmansyah',
            'Basuki Yuni Antoro',
            'Kurniawansyah'
        ]
        if nama and any(nama.strip().lower() == s.lower() for s in superusers):
            all_data = True

        # Ambil data dari sheet Recapcuti
        scope = ['https://spreadsheets.google.com/feeds', 'https://www.googleapis.com/auth/drive']
        creds = ServiceAccountCredentials.from_json_keyfile_name(GOOGLE_SHEETS_CREDENTIALS_PATH, scope)
        client = gspread.authorize(creds)
        spreadsheet = client.open_by_key(GOOGLE_SHEET_ID)
        worksheet_names = [ws.title for ws in spreadsheet.worksheets()]
        print(f"[DEBUG] Worksheet yang ditemukan di Google Sheet: {worksheet_names}")
        try:
            sheet = spreadsheet.worksheet('RecapCuti')
        except Exception as e:
            print(f"[ERROR] Worksheet 'RecapCuti' tidak ditemukan! Daftar worksheet: {worksheet_names}")
            raise
        list_of_dicts = sheet.get_all_records()
        print(f"[DEBUG] Jumlah data di sheet RecapCuti: {len(list_of_dicts)}")

        # Filter data
        if all_data:
            filtered = list_of_dicts
        elif nama:
            nama_login = nama.strip().lower()
            filtered = [
                row for row in list_of_dicts
                if nama_login in str(row.get('name', '')).strip().lower()
            ]
            print(f"[DEBUG] Filter nama (parsial): {nama} | Jumlah hasil: {len(filtered)}")
        else:
            print("[ERROR] Nama tidak diberikan!")
            return jsonify({'status': 'error', 'message': 'Nama tidak diberikan'}), 400

        return jsonify({'status': 'success', 'data': filtered})
    except Exception as e:
        import traceback
        print("[ERROR] Exception di /api/rekap_cuti:")
        traceback.print_exc()
        return jsonify({'status': 'error', 'message': f'Gagal mengambil data rekap cuti: {e}'}), 500

@app.route('/api/absen', methods=['POST'])
def absen():
    try:
        data = request.get_json()
        nama = data.get('nama')
        departemen = data.get('departemen')
        email = data.get('email')
        status = data.get('status')
        waktu = data.get('waktu')

        if not all([nama, departemen, email, status, waktu]):
            return jsonify({'status': 'error', 'message': 'Data tidak lengkap'}), 400

        # Tulis ke Google Sheet Absensi
        scope = ['https://spreadsheets.google.com/feeds', 'https://www.googleapis.com/auth/drive']
        creds = ServiceAccountCredentials.from_json_keyfile_name(GOOGLE_SHEETS_CREDENTIALS_PATH, scope)
        client = gspread.authorize(creds)
        spreadsheet = client.open_by_key(GOOGLE_SHEET_ID)
        sheet = spreadsheet.worksheet('Absensi')
        sheet.append_row([nama, departemen, email, status, waktu])

        return jsonify({'status': 'success', 'message': 'Absensi berhasil dicatat'})
    except Exception as e:
        import traceback
        print("[ERROR] Exception di /api/absen:")
        traceback.print_exc()
        return jsonify({'status': 'error', 'message': f'Gagal mencatat absensi: {e}'}), 500

import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart

def send_approval_email(admin_email, pengajuan_id, data):
    approve_link = f"http://127.0.0.1:5000/api/approve_cuti?id={pengajuan_id}&action=approve"
    reject_link = f"http://127.0.0.1:5000/api/approve_cuti?id={pengajuan_id}&action=reject"
    html = f"""
    <h3>Pengajuan Cuti Baru</h3>
    <p>Nama: {data.get('nama','')}<br>
    Departemen: {data.get('departemen','')}<br>
    Tanggal: {data.get('start_date','')} s/d {data.get('end_date','')}<br>
    Jenis: {data.get('leave_type','')}<br>
    Alasan: {data.get('remarks','')}</p>
    <a href=\"{approve_link}\" style=\"padding:10px 20px;background:#28a745;color:#fff;text-decoration:none;border-radius:5px;\">Setujui</a>
    <a href=\"{reject_link}\" style=\"padding:10px 20px;background:#dc3545;color:#fff;text-decoration:none;border-radius:5px;margin-left:10px;\">Tolak</a>
    """
    msg = MIMEMultipart()
    msg['From'] = 'hrm.suryakancana@the101hotels.com'
    msg['To'] = admin_email
    msg['Subject'] = 'Pengajuan Cuti Baru'
    msg.attach(MIMEText(html, 'html'))
    # Kirim email via SMTP Gmail
    smtp_server = 'smtp.gmail.com'
    smtp_port = 465
    smtp_user = 'hrm.suryakancana@the101hotels.com'
    smtp_pass = 'lgch xjlr aufo alzi'
    with smtplib.SMTP_SSL(smtp_server, smtp_port) as server:
        server.login(smtp_user, smtp_pass)
        server.sendmail(msg['From'], [msg['To']], msg.as_string())

@app.route('/api/approve_cuti')
def approve_cuti():
    pengajuan_id = request.args.get('id')
    action = request.args.get('action')
    # Update status di Google Sheet berdasarkan id dan action
    try:
        # Ambil data dari sheet Pengajuan Cuti
        scope = ['https://spreadsheets.google.com/feeds', 'https://www.googleapis.com/auth/drive']
        creds = ServiceAccountCredentials.from_json_keyfile_name(GOOGLE_SHEETS_CREDENTIALS_PATH, scope)
        client = gspread.authorize(creds)
        spreadsheet = client.open_by_key(GOOGLE_SHEET_ID)
        sheet = spreadsheet.worksheet('Pengajuan Cuti')
        # Cari baris dengan id yang sesuai (id = nomor urut/row+2)
        row_idx = int(pengajuan_id)
        status_col = 8  # Misal kolom ke-8 untuk status
        if action == 'approve':
            sheet.update_cell(row_idx, status_col, 'Disetujui')
            return "Pengajuan cuti disetujui."
        elif action == 'reject':
            sheet.update_cell(row_idx, status_col, 'Ditolak')
            return "Pengajuan cuti ditolak."
        else:
            return "Aksi tidak valid.", 400
    except Exception as e:
        return f"Gagal update status: {e}", 500

@app.route('/api/pengajuan_cuti', methods=['POST'])
def pengajuan_cuti():
    try:
        data = request.get_json()
        nama = data.get('nama')
        departemen = data.get('departemen')
        position = data.get('position')
        start_date = data.get('start_date')
        end_date = data.get('end_date')
        lengthDays = data.get('lengthDays')
        leave_type = data.get('leave_type')
        remarks = data.get('remarks')
        if not all([nama, departemen, position, start_date, end_date, lengthDays, leave_type, remarks]):
            return jsonify({'status': 'error', 'message': 'Data tidak lengkap'}), 400
        # Tulis ke Google Sheet Pengajuan Cuti
        scope = ['https://spreadsheets.google.com/feeds', 'https://www.googleapis.com/auth/drive']
        creds = ServiceAccountCredentials.from_json_keyfile_name(GOOGLE_SHEETS_CREDENTIALS_PATH, scope)
        client = gspread.authorize(creds)
        spreadsheet = client.open_by_key(GOOGLE_SHEET_ID)
        sheet = spreadsheet.worksheet('Pengajuan Cuti')
        # Tambahkan data, status default "Menunggu Persetujuan"
        row = [nama, departemen, position, start_date, end_date, lengthDays, leave_type, remarks, "Menunggu Persetujuan"]
        sheet.append_row(row)
        # Dapatkan nomor baris pengajuan (baris terakhir)
        pengajuan_id = len(sheet.get_all_values())
        # Kirim email ke admin
        send_approval_email('it.suryakancana@the101hotels.com', pengajuan_id, {
            'nama': nama,
            'departemen': departemen,
            'position': position,
            'start_date': start_date,
            'end_date': end_date,
            'lengthDays': lengthDays,
            'leave_type': leave_type,
            'remarks': remarks
        })
        return jsonify({'status': 'success', 'message': 'Pengajuan cuti berhasil dikirim'})
    except Exception as e:
        import traceback
        print("[ERROR] Exception di /api/pengajuan_cuti:")
        traceback.print_exc()
        return jsonify({'status': 'error', 'message': f'Gagal mengirim pengajuan cuti: {e}'}), 500

@app.route('/api/status_pengajuan_cuti', methods=['POST'])
def status_pengajuan_cuti():
    try:
        data = request.get_json()
        nama = data.get('nama')
        if not nama:
            return jsonify({'status': 'error', 'message': 'Nama tidak diberikan'}), 400
        # Ambil data dari sheet Pengajuan Cuti
        scope = ['https://spreadsheets.google.com/feeds', 'https://www.googleapis.com/auth/drive']
        creds = ServiceAccountCredentials.from_json_keyfile_name(GOOGLE_SHEETS_CREDENTIALS_PATH, scope)
        client = gspread.authorize(creds)
        spreadsheet = client.open_by_key(GOOGLE_SHEET_ID)
        sheet = spreadsheet.worksheet('Pengajuan Cuti')
        list_of_dicts = sheet.get_all_records()
        # Ambil semua pengajuan milik user
        user_pengajuan = [row for row in list_of_dicts if nama.strip().lower() in str(row.get('nama','')).strip().lower()]
        return jsonify({'status': 'success', 'data': user_pengajuan})
    except Exception as e:
        import traceback
        print("[ERROR] Exception di /api/status_pengajuan_cuti:")
        traceback.print_exc()
        return jsonify({'status': 'error', 'message': f'Gagal mengambil status pengajuan cuti: {e}'}), 500

@app.route('/')
def index():
    return send_from_directory('templates', 'index.html')

if __name__ == '__main__':
    app.run(debug=True)
