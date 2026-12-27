// Oy verme: sayfa yenilenmeden sonuç gösterir. JavaScript kapalıysa form normal gönderilir.
(function () {
  "use strict";

  function setBusy(block, busy) {
    block.setAttribute("aria-busy", busy ? "true" : "false");
    block.querySelectorAll("button").forEach(function (button) {
      button.disabled = busy;
    });
  }

  function setStatus(block, message) {
    var status = block.querySelector(".vote-status");
    if (status) status.textContent = message;
  }

  function renderResults(block, data) {
    var list = block.querySelector(".vote-list");
    var labels = {};
    list.querySelectorAll("button").forEach(function (button) {
      labels[button.value] = button.textContent;
    });

    var ownerStats = block.querySelector(".owner-stats");
    if (ownerStats) ownerStats.remove();

    list.textContent = "";
    data.options.forEach(function (option, index) {
      var item = document.createElement("li");
      var bar = document.createElement("div");
      bar.className = "option-bar opt-" + (index + 1);

      var fill = document.createElement("span");
      fill.className = "option-bar-fill";
      fill.style.width = "0%";

      var label = document.createElement("span");
      label.className = "option-bar-label";
      if (option.id === data.selected_option_id) {
        var check = document.createElement("span");
        check.setAttribute("aria-hidden", "true");
        check.textContent = "✓";
        var hidden = document.createElement("span");
        hidden.className = "visually-hidden";
        hidden.textContent = "Senin seçimin:";
        label.appendChild(check);
        label.appendChild(document.createTextNode(" "));
        label.appendChild(hidden);
        label.appendChild(document.createTextNode(" "));
      }
      label.appendChild(document.createTextNode(labels[option.id] || ""));

      var value = document.createElement("span");
      value.className = "option-bar-value";
      value.textContent = option.percent + "%";

      bar.appendChild(fill);
      bar.appendChild(label);
      bar.appendChild(value);
      item.appendChild(bar);
      list.appendChild(item);

      // Dolum animasyonu: genişliği bir sonraki karede hedef yüzdeye çıkarır.
      requestAnimationFrame(function () {
        fill.style.width = option.percent + "%";
      });
    });

    block.querySelector(".vote-total").textContent = data.total_votes + " oy";
  }

  function handleSubmit(event) {
    if (!window.fetch) return;
    event.preventDefault();

    var form = event.currentTarget;
    var block = form.closest(".vote-block");
    var submitter = event.submitter;
    if (!block || !submitter || !submitter.value) return;

    var body = new FormData(form);
    body.set("option_id", submitter.value);

    setBusy(block, true);
    setStatus(block, "");

    fetch(form.action, {
      method: "POST",
      body: body,
      credentials: "same-origin",
      headers: {
        Accept: "application/json",
        "X-CSRFToken": body.get("csrfmiddlewaretoken") || "",
      },
    })
      .then(function (response) {
        return response.json().then(function (data) {
          return { ok: response.ok, status: response.status, data: data };
        });
      })
      .then(function (result) {
        if (result.ok || result.status === 409) {
          if (result.data.options) renderResults(block, result.data);
          if (result.status === 409) {
            setStatus(block, "Bu anket için zaten oy verdin.");
          } else {
            setStatus(block, "Oyun kaydedildi.");
          }
          setBusy(block, false);
          return;
        }
        setStatus(block, result.data.error || "Bir sorun oldu. Tekrar dene.");
        setBusy(block, false);
      })
      .catch(function () {
        setStatus(block, "Bağlantı hatası. Lütfen tekrar dene.");
        setBusy(block, false);
      });
  }

  document.querySelectorAll("form.vote-form").forEach(function (form) {
    form.addEventListener("submit", handleSubmit);
  });
})();