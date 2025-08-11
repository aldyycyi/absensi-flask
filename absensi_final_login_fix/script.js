
document.getElementById("cutiForm").addEventListener("submit", function(e) {
  e.preventDefault();
  const form = e.target;
  const data = Object.fromEntries(new FormData(form).entries());

  const start = new Date(data.start_date);
  const end = new Date(data.end_date);
  const timeDiff = end - start;
  const days = timeDiff / (1000 * 60 * 60 * 24) + 1;
  if (days < 1) {
    alert("Tanggal akhir harus setelah tanggal mulai.");
    return;
  }
  data.lengthDays = days;
  form.lengthDays.value = days;

  fetch("https://script.google.com/macros/s/AKfycbxBVaqokE8jQzHswvTZ__sC5mb5Vue7I8ecQyBgPrM_LALZKlXcZMjmxiNVoqnoihOe/exec", {
    method: "POST",
    mode: "no-cors",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(data)
  })
  .then(() => {
    alert("Pengajuan cuti berhasil dikirim!");
    form.reset();
  })
  .catch(() => {
    alert("Terjadi kesalahan saat mengirim pengajuan.");
  });
});

document.querySelector('input[name="start_date"]').addEventListener("change", updateDays);
document.querySelector('input[name="end_date"]').addEventListener("change", updateDays);

function updateDays() {
  const start = new Date(document.querySelector('input[name="start_date"]').value);
  const end = new Date(document.querySelector('input[name="end_date"]').value);
  if (start && end && !isNaN(start) && !isNaN(end)) {
    const days = Math.floor((end - start) / (1000 * 60 * 60 * 24)) + 1;
    document.querySelector('input[name="lengthDays"]').value = days > 0 ? days : '';
  }
}
