<?php
// Cron job untuk sinkronisasi otomatis data karyawan
// Jalankan file ini setiap 5 menit dengan cron job:
// */5 * * * * php /path/to/cron-sync.php

$logFile = 'data/sync-log.txt';

function writeLog($message) {
    global $logFile;
    $timestamp = date('Y-m-d H:i:s');
    $logEntry = "[$timestamp] $message\n";
    file_put_contents($logFile, $logEntry, FILE_APPEND | LOCK_EX);
}

try {
    writeLog("Memulai sinkronisasi otomatis...");
    
    // Include dan jalankan sync-data.php
    ob_start();
    include 'sync-data.php';
    $result = ob_get_clean();
    
    $data = json_decode($result, true);
    
    if ($data && $data['status'] === 'success') {
        writeLog("✅ Sinkronisasi berhasil: " . $data['message'] . " (" . $data['count'] . " records)");
    } else {
        writeLog("❌ Sinkronisasi gagal: " . ($data['message'] ?? 'Unknown error'));
    }
    
} catch (Exception $e) {
    writeLog("❌ Error: " . $e->getMessage());
}

writeLog("Sinkronisasi selesai\n");
?>
