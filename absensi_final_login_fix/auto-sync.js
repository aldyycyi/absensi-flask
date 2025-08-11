// Auto-sync system untuk update data karyawan
class AutoSync {
    constructor() {
        this.syncInterval = 5 * 60 * 1000; // 5 menit
        this.isRunning = false;
        this.lastSync = null;
    }

    async syncData() {
        try {
            console.log('🔄 Memulai sinkronisasi data...');
            
            const response = await fetch('sync-data.php', {
                method: 'GET',
                cache: 'no-cache'
            });
            
            const result = await response.json();
            
            if (result.status === 'success') {
                this.lastSync = new Date();
                console.log('✅ Sinkronisasi berhasil:', result.message);
                console.log(`📊 Data karyawan: ${result.count} records`);
                
                // Trigger event untuk update UI
                window.dispatchEvent(new CustomEvent('dataUpdated', {
                    detail: { count: result.count, timestamp: result.timestamp }
                }));
                
                return true;
            } else {
                console.error('❌ Sinkronisasi gagal:', result.message);
                return false;
            }
            
        } catch (error) {
            console.error('❌ Error sinkronisasi:', error.message);
            return false;
        }
    }

    start() {
        if (this.isRunning) return;
        
        this.isRunning = true;
        console.log('🚀 Auto-sync dimulai (interval: 5 menit)');
        
        // Sync pertama kali
        this.syncData();
        
        // Set interval untuk sync berkala
        this.intervalId = setInterval(() => {
            this.syncData();
        }, this.syncInterval);
    }

    stop() {
        if (!this.isRunning) return;
        
        this.isRunning = false;
        clearInterval(this.intervalId);
        console.log('⏹️ Auto-sync dihentikan');
    }

    async forceSync() {
        console.log('🔥 Force sync dimulai...');
        return await this.syncData();
    }

    getStatus() {
        return {
            isRunning: this.isRunning,
            lastSync: this.lastSync,
            nextSync: this.isRunning ? new Date(Date.now() + this.syncInterval) : null
        };
    }
}

// Instance global
window.autoSync = new AutoSync();

// Auto-start saat halaman dimuat
document.addEventListener('DOMContentLoaded', () => {
    window.autoSync.start();
});

// Stop saat halaman akan ditutup
window.addEventListener('beforeunload', () => {
    window.autoSync.stop();
});
