/**
 * AI-IDS — Frontend Script
 * Handles demo sample buttons, drag-and-drop upload, and small UX touches.
 */

(function () {
  "use strict";

  // ── Demo buttons (predict page) ──────────────────────────────────────────

  function fillForm(sample) {
    if (!sample) return;
    Object.entries(sample).forEach(([key, value]) => {
      const el = document.getElementById(key);
      if (!el) return;
      if (el.tagName === "SELECT") {
        // Try to match option value
        const opts = Array.from(el.options);
        const match = opts.find(o => o.value === String(value));
        if (match) el.value = match.value;
      } else {
        el.value = value;
      }
    });
    // Flash a subtle highlight
    document.querySelectorAll(".ids-input, .ids-select").forEach(el => {
      el.style.transition = "background 0.4s";
      el.style.background  = "rgba(0,200,255,0.08)";
      setTimeout(() => { el.style.background = ""; }, 600);
    });
  }

  function clearForm() {
    document.querySelectorAll(".ids-input").forEach(el => { el.value = "0"; });
    document.querySelectorAll(".ids-select").forEach(el => { el.selectedIndex = 0; });
  }

  const btnNormal = document.getElementById("btnNormal");
  const btnAttack = document.getElementById("btnAttack");
  const btnClear  = document.getElementById("btnClear");

  if (btnNormal) {
    btnNormal.addEventListener("click", function () {
      const sample = window.IDS_NORMAL_SAMPLE;
      if (sample) { fillForm(sample); }
    });
  }

  if (btnAttack) {
    btnAttack.addEventListener("click", function () {
      const sample = window.IDS_ATTACK_SAMPLE;
      if (sample) { fillForm(sample); }
    });
  }

  if (btnClear) {
    btnClear.addEventListener("click", clearForm);
  }

  // ── CSV upload drop zone ─────────────────────────────────────────────────

  const dropZone  = document.getElementById("dropZone");
  const csvFile   = document.getElementById("csvFile");
  const fileInfo  = document.getElementById("fileInfo");
  const fileName  = document.getElementById("fileName");
  const fileSize  = document.getElementById("fileSize");
  const uploadBtn = document.getElementById("uploadBtn");

  function formatBytes(bytes) {
    if (bytes < 1024)       return bytes + " B";
    if (bytes < 1048576)    return (bytes / 1024).toFixed(1) + " KB";
    return (bytes / 1048576).toFixed(1) + " MB";
  }

  function handleFileSelected(file) {
    if (!file) return;
    if (!file.name.toLowerCase().endsWith(".csv")) {
      alert("Please select a CSV file.");
      return;
    }
    if (fileName) fileName.textContent = file.name;
    if (fileSize) fileSize.textContent = formatBytes(file.size);
    if (fileInfo) fileInfo.classList.remove("d-none");
    if (uploadBtn) uploadBtn.disabled = false;
  }

  if (csvFile) {
    csvFile.addEventListener("change", function () {
      handleFileSelected(this.files[0]);
    });
  }

  if (dropZone) {
    dropZone.addEventListener("dragover", function (e) {
      e.preventDefault();
      dropZone.classList.add("drag-over");
    });

    dropZone.addEventListener("dragleave", function () {
      dropZone.classList.remove("drag-over");
    });

    dropZone.addEventListener("drop", function (e) {
      e.preventDefault();
      dropZone.classList.remove("drag-over");
      const file = e.dataTransfer.files[0];
      if (file && csvFile) {
        // Assign via DataTransfer
        const dt = new DataTransfer();
        dt.items.add(file);
        csvFile.files = dt.files;
        handleFileSelected(file);
      }
    });
  }

  // ── Form submit loading state ────────────────────────────────────────────

  const predictForm = document.getElementById("predictForm");
  if (predictForm) {
    predictForm.addEventListener("submit", function () {
      const btn = predictForm.querySelector('[type="submit"]');
      if (btn) {
        btn.disabled  = true;
        btn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Analysing…';
      }
    });
  }

  const uploadForm = document.getElementById("uploadForm");
  if (uploadForm) {
    uploadForm.addEventListener("submit", function () {
      if (uploadBtn) {
        uploadBtn.disabled  = true;
        uploadBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Processing…';
      }
    });
  }

  // ── Auto-dismiss alerts ──────────────────────────────────────────────────

  document.querySelectorAll(".ids-alert").forEach(function (el) {
    setTimeout(function () {
      const bsAlert = bootstrap && bootstrap.Alert ? new bootstrap.Alert(el) : null;
      if (bsAlert) bsAlert.close();
    }, 6000);
  });

})();
