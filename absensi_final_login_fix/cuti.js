document.getElementById("cutiForm").addEventListener("submit", function (e) {
  e.preventDefault();

  const nama = document.getElementById("nama").value.trim();
  const departemen = document.getElementById("departemen").value.trim();
  const position = document.getElementById("position").value.trim();
  const start_date = document.getElementById("start_date").value;
  const end_date = document.getElementById("end_date").value;
  const leave_type = document.getElementById("leave_type").value;
  const remarks = document.getElementById("remarks").value.trim();
  const length_days = document.getElementById("length_days").value;

  const data = {
    nama,
    departemen,
    position,
    start_date,
    end_date,
    leave_type,
    remarks,
    lengthDays: length_days
  };

  fetch("https://script.google.com/macros/s/AKfycbzSyn0Z0iNda5aqMPGW0I2i5eWxDzfmj_Kvt0nxGJLikGXoO2YT8KFRLOXJJCABpqa-/exec", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data),
  })
    .then(res => res.ok ? "✅ Pengajuan berhasil dikirim." : "❌ Gagal mengirim data.")
    .then(msg => document.getElementById("status").textContent = msg)
    .catch(err => document.getElementById("status").textContent = "❌ Terjadi kesalahan saat mengirim.");
});

document.getElementById("start_date").addEventListener("change", hitungHari);
document.getElementById("end_date").addEventListener("change", hitungHari);

function hitungHari() {
  const start = new Date(document.getElementById("start_date").value);
  const end = new Date(document.getElementById("end_date").value);
  if (start && end && end >= start) {
    const selisih = Math.ceil((end - start) / (1000 * 60 * 60 * 24)) + 1;
    document.getElementById("length_days").value = selisih;
  } else {
    document.getElementById("length_days").value = "";
  }
}
