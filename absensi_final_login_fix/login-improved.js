// Login system yang diperbaiki dengan fallback ke data lokal
class LoginSystem {
    constructor() {
        this.SALT = "phm_hotel_secure_salt_1CoqqUd4DzKk3A-Macgz2JGrNHfCNRcQET-ywwauQccs";
        this.SHEETDB_API = 'https://sheetdb.io/api/v1/r20id4v7dqi4z';
        this.SHEET_NAME = 'loginkaryawan';
        this.LOCAL_DATA_FILE = 'data/data-karyawan.json';
    }

    cleanPin(pin) {
        return pin.toString().trim().replace(/\D/g, '').slice(0, 4);
    }

    async hashPIN(pin) {
        const clean = this.cleanPin(pin);
        if (!clean) throw new Error('PIN tidak valid');
        
        const encoder = new TextEncoder();
        const data = encoder.encode(clean + this.SALT);
        const hashBuffer = await crypto.subtle.digest('SHA-256', data);
        const hashArray = Array.from(new Uint8Array(hashBuffer));
        return hashArray.map(b => b.toString(16).padStart(2, '0')).join('');
    }

    async getKaryawanData() {
        try {
            // Coba ambil dari data lokal terlebih dahulu
            const localResponse = await fetch(this.LOCAL_DATA_FILE + '?v=' + Date.now());
            
            if (localResponse.ok) {
                const localData = await localResponse.json();
                if (Array.isArray(localData) && localData.length > 0) {
                    console.log('✅ Menggunakan data lokal');
                    return localData;
                }
            }
        } catch (error) {
            console.log('⚠️ Data lokal tidak tersedia, menggunakan SheetDB');
        }

        // Fallback ke SheetDB jika data lokal tidak ada
        const now = Date.now();
        const cacheBuster = `timestamp=${now}&v=${Math.random()}`;
        
        const response = await fetch(`${this.SHEETDB_API}?sheet=${this.SHEET_NAME}&${cacheBuster}`, {
            method: 'GET',
            headers: {
                'Cache-Control': 'no-cache, no-store, must-revalidate',
                'Pragma': 'no-cache',
                'Expires': '0'
            }
        });

        if (response.status === 429) {
            throw new Error("Server sedang sibuk (rate limit). Silakan tunggu 1-2 menit lalu coba lagi.");
        }

        if (!response.ok) {
            throw new Error(`HTTP error! status: ${response.status}`);
        }

        const data = await response.json();
        
        if (!Array.isArray(data)) {
            throw new Error('Format data tidak valid dari server');
        }

        if (data.length < 1) {
            throw new Error('Data kosong di sheet');
        }

        console.log('✅ Menggunakan data dari SheetDB');
        return data;
    }

    async findKaryawanByPin(pin, users) {
        const hashedPIN = await this.hashPIN(pin);
        return users.find(u => 
            u.pin_hash && 
            u.pin_hash.toString().trim().toLowerCase() === hashedPIN.toLowerCase()
        );
    }

    async login(pin) {
        const cleanedPin = this.cleanPin(pin);
        if (!cleanedPin || cleanedPin.length !== 4) {
            throw new Error('PIN harus berupa 4 digit angka');
        }

        const users = await this.getKaryawanData();
        const user = await this.findKaryawanByPin(pin, users);

        if (!user) {
            throw new Error('PIN tidak valid. Pastikan PIN benar atau hubungi HRD.');
        }

        // Simpan data user ke localStorage
        localStorage.setItem('namaKaryawan', user.nama || '-');
        localStorage.setItem('departemen', user.departemen || '-');
        localStorage.setItem('email', user.email || '-');

        return user;
    }
}

// Inisialisasi sistem login
const loginSystem = new LoginSystem();

// Event handler untuk form login
document.getElementById('loginForm').addEventListener('submit', async (e) => {
    e.preventDefault();
    
    const pinInput = document.getElementById('pinInput');
    const pin = pinInput.value;
    const button = document.getElementById('loginBtn');
    const btnText = document.getElementById('btnText');
    const spinner = document.getElementById('btnSpinner');
    const errorMsg = document.getElementById('errorMsg');
    const successMsg = document.getElementById('successMsg');

    // Reset pesan
    errorMsg.textContent = '';
    successMsg.textContent = '';

    // Validasi PIN
    if (!pin || !loginSystem.cleanPin(pin)) {
        errorMsg.textContent = 'PIN harus berupa 6 digit angka';
        return;
    }

    // Tampilkan loading
    button.disabled = true;
    btnText.style.display = 'none';
    spinner.style.display = 'inline-block';

    try {
        await loginSystem.login(pin);
        successMsg.textContent = 'Login berhasil! Mengalihkan...';
        
        setTimeout(() => {
            window.location.href = 'home.html';
        }, 800);

    } catch (error) {
        if (error.message && error.message.includes("rate limit")) {
            errorMsg.textContent = 'Server sedang sibuk (rate limit). Mohon tunggu 1-2 menit lalu coba lagi.';
        } else if (!navigator.onLine) {
            errorMsg.textContent = 'Tidak ada koneksi internet. Periksa jaringan Anda.';
        } else {
            errorMsg.textContent = error.message;
        }
    } finally {
        // Reset UI
        button.disabled = false;
        btnText.style.display = 'inline-block';
        spinner.style.display = 'none';
        pinInput.value = '';
    }
});

// Reset form saat halaman dimuat
window.addEventListener('pageshow', () => {
    document.getElementById('loginForm').reset();
});
