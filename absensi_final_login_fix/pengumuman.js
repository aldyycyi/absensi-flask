
const sheetUrl = "https://sheetdb.io/api/v1/r20id4v7dqi4z?sheet=Pengumuman";

function togglePopup() {
  const popup = document.getElementById("popup");
  popup.classList.toggle("hidden");
}

window.onload = async () => {
  const notifDot = document.getElementById("notifDot");
  const list = document.getElementById("announcementList");

  try {
    const res = await fetch(sheetUrl);
    const data = await res.json();

    if (data.length > 0) {
      notifDot.style.display = 'block';
      list.innerHTML = data.map(item => `
        <div style="margin-bottom:10px;">
          <strong>${item.judul}</strong><br>
          <small>${item.tanggal}</small>
          <p>${item.isi}</p>
        </div>
      `).join('');
    } else {
      notifDot.style.display = 'none';
      list.innerHTML = "<p>Tidak ada pengumuman.</p>";
    }
  } catch (e) {
    list.innerHTML = "<p style='color:red'>Gagal memuat pengumuman.</p>";
  }
};
