"use strict";

(function initTheme() {
  const html   = document.documentElement;
  const btn    = document.getElementById("themeToggle");
  const stored = localStorage.getItem("theme") || "light";

  html.setAttribute("data-bs-theme", stored);
  updateIcon(stored);

  if (btn) {
    btn.addEventListener("click", () => {
      const current = html.getAttribute("data-bs-theme");
      const next    = current === "dark" ? "light" : "dark";
      html.setAttribute("data-bs-theme", next);
      localStorage.setItem("theme", next);
      updateIcon(next);
    });
  }

  function updateIcon(theme) {
    if (!btn) return;
    btn.innerHTML = theme === "dark"
      ? '<i class="bi bi-sun-fill"></i>'
      : '<i class="bi bi-moon-stars-fill"></i>';
    btn.title = theme === "dark" ? "Switch to light mode" : "Switch to dark mode";
  }
})();


function animateCounter(el) {
  const target = parseInt(el.textContent, 10);
  if (isNaN(target) || target === 0) return;
  let current  = 0;
  const step   = Math.max(1, Math.floor(target / 40));
  const timer  = setInterval(() => {
    current = Math.min(current + step, target);
    el.textContent = current;
    if (current >= target) clearInterval(timer);
  }, 30);
}

document.querySelectorAll(".fs-2.fw-bold").forEach(animateCounter);


document.querySelectorAll(".alert").forEach(alert => {
  setTimeout(() => {
    const bsAlert = bootstrap.Alert.getOrCreateInstance(alert);
    bsAlert.close();
  }, 5000);
});


document.querySelectorAll('[data-bs-toggle="tooltip"]').forEach(el => {
  new bootstrap.Tooltip(el);
});


document.querySelectorAll('input[type="range"]').forEach(input => {
  const display = document.getElementById(input.id + "_val");
  if (display) {
    display.textContent = input.value;
    input.addEventListener("input", () => { display.textContent = input.value; });
  }
});


const predForm = document.getElementById("predictionForm");
if (predForm) {
  predForm.querySelectorAll('input[type="number"]').forEach(input => {
    input.addEventListener("blur", () => {
      const min = parseFloat(input.min);
      const max = parseFloat(input.max);
      const val = parseFloat(input.value);
      if (!isNaN(min) && val < min) input.value = min;
      if (!isNaN(max) && val > max) input.value = max;
    });
  });
}
