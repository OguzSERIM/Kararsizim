// Anket formu: seçenekleri aşamalı gösterir. JavaScript kapalıyken tüm alanlar görünür kalır.
(function () {
  var form = document.getElementById("poll-form");
  if (!form) return;

  var addButton = document.getElementById("add-option");
  var optionFields = Array.prototype.slice.call(form.querySelectorAll(".option-field"));

  optionFields.forEach(function (field, index) {
    var input = field.querySelector("input");
    if (index >= 2) {
      field.classList.add("is-optional");
      if (!input.value.trim()) field.classList.add("is-collapsed");
    } else {
      var removeButton = field.querySelector(".remove-option");
      if (removeButton) removeButton.remove();
    }
  });

  function visibleCount() {
    return optionFields.filter(function (field) {
      return !field.classList.contains("is-collapsed");
    }).length;
  }

  function updateAddButton() {
    addButton.hidden = visibleCount() >= 5;
  }

  addButton.hidden = false;
  addButton.addEventListener("click", function () {
    var next = optionFields.find(function (field) {
      return field.classList.contains("is-collapsed");
    });
    if (next) {
      next.classList.remove("is-collapsed");
      next.querySelector("input").focus();
    }
    updateAddButton();
  });

  optionFields.forEach(function (field) {
    var removeButton = field.querySelector(".remove-option");
    if (!removeButton) return;
    removeButton.addEventListener("click", function () {
      field.querySelector("input").value = "";
      field.classList.add("is-collapsed");
      updateAddButton();
    });
  });

  form.querySelectorAll(".counter").forEach(function (counter) {
    var input = document.getElementById(counter.getAttribute("data-counter-for"));
    if (!input) return;
    var max = counter.getAttribute("data-max");
    function render() {
      counter.textContent = input.value.length + " / " + max;
    }
    input.addEventListener("input", render);
    render();
  });

  updateAddButton();
})();