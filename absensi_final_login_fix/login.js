document.getElementById("loginForm").addEventListener("submit", async function (e) {
  e.preventDefault();

  const pin = document.getElementById("pinInput").value;
  // Validasi PIN 4 digit angka
  if (!/^[0-9]{4}$/.test(pin)) {
    errorMessage.textContent = "PIN harus 4 digit angka";
    return;
  }
  const errorMessage = document.getElementById("errorMessage");
  errorMessage.textContent = "";

  try {
    const response = await fetch('https://script.google.com/macros/s/AKfycbxMwwRBNBJ-InoXhRd0GarHH1cJVOo7Qw8tHeULBmtuLPRk00LEMOyWmZszZXe36co/exec', {
      method: "POST",
      body: JSON.stringify({ pin }),
      headers: {
        "Content-Type": "application/json"
      }
    });

    const result = await response.json();

    if (result.result === "success") {
      localStorage.setItem("nama", result.nama);
      localStorage.setItem("departemen", result.departemen);
      localStorage.setItem("email", result.email);
      window.location.href = "home.html";
    } else {
      errorMessage.textContent = "PIN salah atau tidak ditemukan.";
    }
  } catch (error) {
    console.error("Login error:", error);
    errorMessage.textContent = "Login error: Failed to fetch";
  }
});
