# Setup Auto-Update System

## Yang Sudah Dibuat:

1. **sync-data.php** - Script PHP untuk sinkronisasi data dari sheet ke file lokal
2. **auto-sync.js** - Auto-sync JavaScript (5 menit sekali)
3. **login-improved.js** - Login system yang diperbaiki dengan fallback ke data lokal
4. **cron-sync.php** - Cron job untuk sinkronisasi server

## Cara Setup:

### 1. Setup Server PHP

```bash
# Jika menggunakan XAMPP/WAMP, copy folder ke htdocs
# Atau jalankan PHP built-in server:
php -S localhost:8000
```

### 2. Test Sinkronisasi Manual

Buka browser: `http://localhost:8000/sync-data.php`

Akan terlihat response:
```json
{
  "status": "success",
  "message": "Data berhasil disinkronisasi",
  "count": 10,
  "timestamp": "2024-01-01 12:00:00"
}
```

### 3. Setup Cron Job (Linux/Mac)

```bash
# Edit crontab
crontab -e

# Tambahkan baris ini untuk sync setiap 5 menit:
*/5 * * * * php /path/to/your/project/cron-sync.php
```

### 4. Setup Task Scheduler (Windows)

1. Buka Task Scheduler
2. Create Basic Task
3. Trigger: Daily, repeat every 5 minutes
4. Action: Start program `php.exe`
5. Arguments: `C:\path\to\your\project\cron-sync.php`

## Fitur Auto-Update:

### 1. **Dual Source System**
- Prioritas: Data lokal → SheetDB API
- Otomatis fallback jika satu sumber error

### 2. **Auto-Sync JavaScript**
- Sync setiap 5 menit otomatis
- Force sync manual: `window.autoSync.forceSync()`
- Status: `window.autoSync.getStatus()`

### 3. **Server-Side Sync**
- PHP script untuk sinkronisasi background
- Log file di `data/sync-log.txt`
- Timestamp tracking

## Monitoring:

### 1. Cek Status Sync
```javascript
// Di browser console
console.log(window.autoSync.getStatus());
```

### 2. Cek Log File
```bash
tail -f data/sync-log.txt
```

### 3. Cek Data Terakhir
```bash
cat data/last-sync.txt
```

## Troubleshooting:

### Error "Data kosong"
1. Cek koneksi internet
2. Cek API SheetDB masih aktif
3. Cek format data di Google Sheet

### Error PHP
1. Pastikan PHP extensions aktif: `curl`, `json`
2. Cek file permissions untuk folder `data/`
3. Cek error log PHP

### Auto-sync tidak jalan
1. Cek console browser untuk error JavaScript
2. Pastikan file `auto-sync.js` ter-load
3. Restart browser/clear cache

## Struktur File Final:

```
project/
├── data/
│   ├── data-karyawan.json    # Data lokal
│   ├── last-sync.txt         # Timestamp sync
│   └── sync-log.txt          # Log sync
├── sync-data.php             # API sync
├── cron-sync.php             # Cron job
├── auto-sync.js              # Auto-sync JS
├── login-improved.js         # Login system
└── index.html                # Login page
```

## Update Workflow:

1. **User update Google Sheet** → 
2. **Cron/Auto-sync detect changes** → 
3. **Download & save to local JSON** → 
4. **App uses local data** → 
5. **No more rate limits!** ✅
