# Sistem Absensi PHM Hotel - Versi Lokal

## 🚀 Cara Menjalankan

### 1. Start Server PHP
```bash
# Buka terminal di folder project
php -S localhost:8000

# Atau gunakan XAMPP/WAMP, copy folder ke htdocs
```

### 2. Akses Aplikasi
- **Login Karyawan**: `http://localhost:8000/index.html`
- **Admin Panel**: `http://localhost:8000/admin.html`

## 👤 Login Test

### Akun Sample:
- **Admin**: PIN `123456`
- **John Doe**: PIN `111111`

## 🔧 Fitur Lengkap

### ✅ Sistem Login
- Login menggunakan PIN 6 digit
- Validasi real-time
- Loading animation
- Error handling

### ✅ Admin Panel
- Tambah karyawan baru
- Edit data karyawan
- Hapus karyawan
- Lihat semua karyawan

### ✅ Database Lokal
- File JSON sebagai database
- No dependency external
- Backup otomatis
- Fast response

## 📁 Struktur File

```
project/
├── index.html          # Halaman login
├── admin.html          # Panel admin
├── api.php            # Backend API
├── data/
│   └── karyawan.json  # Database karyawan
├── home.html          # Dashboard (existing)
└── README.md          # Dokumentasi
```

## 🔐 Keamanan

- PIN di-hash dengan SHA-256
- Salt untuk keamanan extra
- Validasi input server-side
- CORS protection

## 🛠️ Cara Tambah Karyawan Baru

### Via Admin Panel:
1. Buka `http://localhost:8000/admin.html`
2. Isi form "Tambah Karyawan Baru"
3. Masukkan: Nama, Departemen, Email, PIN (6 digit)
4. Klik "Simpan"

### Manual (Jika perlu):
1. Buka `data/karyawan.json`
2. Tambah objek baru dengan format:
```json
{
    "id": "emp_unique_id",
    "nama": "Nama Lengkap",
    "departemen": "Departemen",
    "email": "email@domain.com",
    "pin": "123456",
    "pin_hash": "hashed_value",
    "created_at": "2024-01-01 12:00:00"
}
```

## 🐛 Troubleshooting

### Error "PIN tidak valid"
- Pastikan PIN benar-benar 6 digit angka
- Cek di admin panel apakah data karyawan ada
- Restart server PHP

### Error "koneksi"
- Pastikan server PHP berjalan di `localhost:8000`
- Cek firewall/antivirus tidak block
- Buka browser console untuk detail error

### File tidak bisa ditulis
- Pastikan folder `data/` ada dan writable
- Linux/Mac: `chmod 755 data/`
- Windows: cek permissions folder

## 📞 Support

Jika masih ada masalah:
1. Cek console browser (F12)
2. Cek error log PHP
3. Pastikan semua file ada di tempat yang benar

**Sekarang sistem 100% lokal, tidak perlu internet untuk login!** 🎉
