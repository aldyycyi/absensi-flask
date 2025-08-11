<?php
header('Content-Type: application/json');
$dataFile = __DIR__ . '/data/karyawan.json';

// Fungsi untuk hash PIN dengan salt yang sama seperti di frontend
function hashPin($pin) {
    $salt = "phm_hotel_secure_salt_1CoqqUd4DzKk3A-Macgz2JGrNHfCNRcQET-ywwauQccs";
    return hash('sha256', $pin . $salt);
}

if ($_SERVER['REQUEST_METHOD'] === 'GET') {
    // Kembalikan data karyawan tanpa pin dan pin_hash
    if (!file_exists($dataFile)) {
        echo json_encode(['status' => 'error', 'message' => 'Data karyawan tidak ditemukan']);
        exit;
    }
    $json = file_get_contents($dataFile);
    $employees = json_decode($json, true);
    $filtered = array_map(function($emp) {
        return [
            'id' => $emp['id'],
            'nama' => $emp['nama'],
            'departemen' => $emp['departemen'],
            'email' => $emp['email'],
            'created_at' => $emp['created_at']
        ];
    }, $employees);
    echo json_encode(['status' => 'success', 'data' => $filtered]);
    exit;
}

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    // Login dengan PIN
    $input = json_decode(file_get_contents('php://input'), true);
    if (!isset($input['pin'])) {
        echo json_encode(['status' => 'error', 'message' => 'PIN tidak diberikan']);
        exit;
    }
    $pin = $input['pin'];
    if (!file_exists($dataFile)) {
        echo json_encode(['status' => 'error', 'message' => 'Data karyawan tidak ditemukan']);
        exit;
    }
    $json = file_get_contents($dataFile);
    $employees = json_decode($json, true);
    $hashedPin = hashPin($pin);
    foreach ($employees as $emp) {
        if ($emp['pin_hash'] === $hashedPin) {
            echo json_encode([
                'status' => 'success',
                'data' => [
                    'nama' => $emp['nama'],
                    'departemen' => $emp['departemen'],
                    'email' => $emp['email']
                ]
            ]);
            exit;
        }
    }
    echo json_encode(['status' => 'error', 'message' => 'PIN tidak valid']);
    exit;
}

echo json_encode(['status' => 'error', 'message' => 'Metode HTTP tidak didukung']);
exit;
?>
<?php