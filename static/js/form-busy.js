// Gönderim sırasında düğmeyi kilitler ve kısa bir durum yazısı gösterir.
// JavaScript kapalıyken form normal şekilde gönderilir.
(function () {
  "use strict";

  document.querySelectorAll("form.js-busy").forEach(function (form) {
    form.addEventListener("submit", function () {
      var button = form.querySelector("button[type='submit']");
      if (!button) return;
      button.disabled = true;
      button.setAttribute("aria-busy", "true");
      button.textContent = button.getAttribute("data-busy-text") || "Gönderiliyor…";
    });
  });
})();