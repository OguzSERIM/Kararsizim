// "Bağlantıyı kopyala" düğmesi. JavaScript kapalıyken bu bölüm gizli kalır.
(function () {
  "use strict";

  var container = document.querySelector("[data-copy-link]");
  if (!container) return;

  container.hidden = false;
  var button = container.querySelector("[data-copy-button]");
  var status = container.querySelector("[data-copy-status]");

  button.addEventListener("click", function () {
    var url = window.location.href;
    if (!navigator.clipboard || !navigator.clipboard.writeText) {
      status.textContent = "Kopyalanamadı. Adres çubuğundan kopyalayabilirsin.";
      return;
    }
    navigator.clipboard.writeText(url).then(
      function () {
        status.textContent = "Bağlantı kopyalandı.";
      },
      function () {
        status.textContent = "Kopyalanamadı. Adres çubuğundan kopyalayabilirsin.";
      }
    );
  });
})();