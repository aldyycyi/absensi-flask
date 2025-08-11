<?php
header('Content-Type: application/json');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, POST');
header('Access-Control-Allow-Headers: Content-Type');

// Konfigurasi
$SHEET_API = 'https://sheetdb.io/api/v1/r20id4v7dqi4z';
$SHEET_NAME = 'loginkaryawan';
$DATA_FILE = 'data/data-karyawan.json';

// Pastikan folder data ada
if (!file_exists('data')) {
    mkdir('data', 0755, true);
}

function fetchSheetData($api, $sheetName) {
    $url = $api . '?sheet=' . $sheetName . '&timestamp=' . time();
    
    $context = stream_context_create([
        'http' => [
            'method' => 'GET',
            'header' => [
                'Cache-Control: no-cache',
                'User-Agent: PHP-Sheet-Sync/1.0'
            ],
            'timeout' => 30
        ]
    ]);
    
    $response = @file_get_contents($url, false, $context);
    
    if ($response === false) {
        throw new Exception('Gagal mengambil data dari sheet');
    }
    
    $data = json_decode($response, true);
    
    if (json_last_error() !== JSON_ERROR_NONE) {
        throw new Exception('Data sheet tidak valid');
    }
    
    return $data;
}

function saveDataToFile($data, $filename) {
    $json = json_encode($data, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE);
    
    if (file_put_contents($filename, $json) === false) {
        throw new Exception('Gagal menyimpan data ke file');
    }
}

try {
    // Ambil data dari sheet
    $sheetData = fetchSheetData($SHEET_API, $SHEET_NAME);
    
    // Simpan ke file lokal
    saveDataToFile($sheetData, $DATA_FILE);
    
    // Update timestamp terakhir sync
    file_put_contents('data/last-sync.txt', date('Y-m-d H:i:s'));
    
    echo json_encode([
        'status' => 'success',
        'message' => 'Data berhasil disinkronisasi',
        'count' => count($sheetData),
        'timestamp' => date('Y-m-d H:i:s')
    ]);
    
} catch (Exception $e) {
    http_response_code(500);
    echo json_encode([
        'status' => 'error',
        'message' => $e->getMessage(),
        'timestamp' => date('Y-m-d H:i:s')
    ]);
}
?>
