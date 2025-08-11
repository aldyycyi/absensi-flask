<?php
header('Content-Type: application/json');
header('Access-Control-Allow-Origin: *');
header('Access-Control-Allow-Methods: GET, POST, PUT, DELETE');
header('Access-Control-Allow-Headers: Content-Type');

$dataFile = 'data/karyawan.json';
$salt = "phm_hotel_secure_salt_1CoqqUd4DzKk3A-Macgz2JGrNHfCNRcQET-ywwauQccs";

// Pastikan folder data ada
if (!file_exists('data')) {
    mkdir('data', 0755, true);
}

// Inisialisasi file jika belum ada
if (!file_exists($dataFile)) {
    file_put_contents($dataFile, '[]');
}

function loadData() {
    global $dataFile;
    $data = file_get_contents($dataFile);
    return json_decode($data, true) ?: [];
}

function saveData($data) {
    global $dataFile;
    return file_put_contents($dataFile, json_encode($data, JSON_PRETTY_PRINT));
}

function hashPin($pin, $salt) {
    return hash('sha256', $pin . $salt);
}

function generateId() {
    return uniqid('emp_', true);
}

$method = $_SERVER['REQUEST_METHOD'];
$action = $_GET['action'] ?? '';

try {
    switch ($method) {
        case 'GET':
            if ($action === 'all') {
                // Ambil semua karyawan (tanpa PIN hash untuk keamanan)
                $data = loadData();
                $result = array_map(function($item) {
                    unset($item['pin_hash']);
                    return $item;
                }, $data);
                echo json_encode(['status' => 'success', 'data' => $result]);
            } elseif ($action === 'login') {
                // Ambil data untuk login (dengan PIN hash)
                $data = loadData();
                echo json_encode(['status' => 'success', 'data' => $data]);
            } else {
                echo json_encode(['status' => 'error', 'message' => 'Action tidak valid']);
            }
            break;

        case 'POST':
            $input = json_decode(file_get_contents('php://input'), true);
            
            if ($action === 'add') {
                // Tambah karyawan baru
                $data = loadData();
                
                $newEmployee = [
                    'id' => generateId(),
                    'nama' => $input['nama'] ?? '',
                    'departemen' => $input['departemen'] ?? '',
                    'email' => $input['email'] ?? '',
                    'pin' => $input['pin'] ?? '',
                    'pin_hash' => hashPin($input['pin'] ?? '', $salt),
                    'created_at' => date('Y-m-d H:i:s')
                ];
                
                // Cek PIN tidak duplikat
                foreach ($data as $emp) {
                    if ($emp['pin'] === $newEmployee['pin']) {
                        echo json_encode(['status' => 'error', 'message' => 'PIN sudah digunakan']);
                        exit;
                    }
                }
                
                $data[] = $newEmployee;
                
                if (saveData($data)) {
                    echo json_encode(['status' => 'success', 'message' => 'Karyawan berhasil ditambahkan']);
                } else {
                    echo json_encode(['status' => 'error', 'message' => 'Gagal menyimpan data']);
                }
                
            } elseif ($action === 'login') {
                // Login
                $pin = $input['pin'] ?? '';
                $hashedPin = hashPin($pin, $salt);
                
                $data = loadData();
                
                foreach ($data as $emp) {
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
            }
            break;

        case 'PUT':
            $input = json_decode(file_get_contents('php://input'), true);
            $id = $input['id'] ?? '';
            
            $data = loadData();
            $found = false;
            
            for ($i = 0; $i < count($data); $i++) {
                if ($data[$i]['id'] === $id) {
                    $data[$i]['nama'] = $input['nama'] ?? $data[$i]['nama'];
                    $data[$i]['departemen'] = $input['departemen'] ?? $data[$i]['departemen'];
                    $data[$i]['email'] = $input['email'] ?? $data[$i]['email'];
                    
                    if (!empty($input['pin'])) {
                        $data[$i]['pin'] = $input['pin'];
                        $data[$i]['pin_hash'] = hashPin($input['pin'], $salt);
                    }
                    
                    $data[$i]['updated_at'] = date('Y-m-d H:i:s');
                    $found = true;
                    break;
                }
            }
            
            if ($found && saveData($data)) {
                echo json_encode(['status' => 'success', 'message' => 'Data berhasil diupdate']);
            } else {
                echo json_encode(['status' => 'error', 'message' => 'Gagal update data']);
            }
            break;

        case 'DELETE':
            $input = json_decode(file_get_contents('php://input'), true);
            $id = $input['id'] ?? '';
            
            $data = loadData();
            $newData = array_filter($data, function($emp) use ($id) {
                return $emp['id'] !== $id;
            });
            
            if (count($newData) < count($data) && saveData(array_values($newData))) {
                echo json_encode(['status' => 'success', 'message' => 'Karyawan berhasil dihapus']);
            } else {
                echo json_encode(['status' => 'error', 'message' => 'Gagal menghapus data']);
            }
            break;

        default:
            echo json_encode(['status' => 'error', 'message' => 'Method tidak didukung']);
    }
    
} catch (Exception $e) {
    echo json_encode(['status' => 'error', 'message' => $e->getMessage()]);
}
?>
