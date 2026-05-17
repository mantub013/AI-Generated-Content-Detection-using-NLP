/**
 * static/js/upload.js
 * Handles drag-and-drop, file validation, preview, progress animation,
 * and loading overlay for the upload page.
 */

(function () {
  "use strict";

  // ── Elements ─────────────────────────────────────────────────────────────
  const dropZone      = document.getElementById("dropZone");
  const fileInput     = document.getElementById("fileInput");
  const browseBtn     = document.getElementById("browseBtn");
  const filePreview   = document.getElementById("filePreview");
  const fileName      = document.getElementById("fileName");
  const fileSize      = document.getElementById("fileSize");
  const fileIconWrap  = document.getElementById("fileIconWrap");
  const fileTypeIcon  = document.getElementById("fileTypeIcon");
  const clearFile     = document.getElementById("clearFile");
  const analyseBtn    = document.getElementById("analyseBtn");
  const uploadForm    = document.getElementById("uploadForm");
  const loadingOverlay = document.getElementById("loadingOverlay");
  const dropIcon      = document.getElementById("dropIcon");

  const ALLOWED = ["application/pdf", "application/vnd.openxmlformats-officedocument.wordprocessingml.document", "text/plain"];
  const ALLOWED_EXTS = [".pdf", ".docx", ".txt"];
  const MAX_SIZE = 16 * 1024 * 1024; // 16 MB

  // ── Icon & colour map ─────────────────────────────────────────────────────
  const FILE_ICONS = {
    pdf:  { icon: "bi-file-earmark-pdf-fill", color: "#ef4444" },
    docx: { icon: "bi-file-earmark-word-fill", color: "#3b82f6" },
    txt:  { icon: "bi-file-earmark-text-fill",  color: "#6b7280" },
  };

  // ── Format helpers ────────────────────────────────────────────────────────
  function formatBytes(bytes) {
    if (bytes < 1024) return bytes + " B";
    if (bytes < 1048576) return (bytes / 1024).toFixed(1) + " KB";
    return (bytes / 1048576).toFixed(1) + " MB";
  }

  function getExt(name) {
    return name.split(".").pop().toLowerCase();
  }

  function isAllowed(file) {
    const ext = getExt(file.name);
    return ALLOWED_EXTS.includes("." + ext) && file.size <= MAX_SIZE;
  }

  // ── Show file preview ─────────────────────────────────────────────────────
  function showPreview(file) {
    const ext  = getExt(file.name);
    const meta = FILE_ICONS[ext] || FILE_ICONS.txt;

    fileName.textContent = file.name;
    fileSize.textContent = formatBytes(file.size);

    fileTypeIcon.className = `bi ${meta.icon}`;
    fileIconWrap.style.color      = meta.color;
    fileIconWrap.style.background = meta.color + "22";

    filePreview.style.display = "block";
    analyseBtn.disabled       = false;

    // Animate drop zone
    dropZone.style.borderColor = "var(--accent)";
    dropIcon.className         = "bi bi-check-circle drop-icon";
    dropIcon.style.color       = "var(--human-color)";
  }

  // ── Reset ─────────────────────────────────────────────────────────────────
  function resetUpload() {
    fileInput.value       = "";
    filePreview.style.display = "none";
    analyseBtn.disabled   = true;
    dropZone.style.borderColor = "";
    dropIcon.className    = "bi bi-cloud-arrow-up drop-icon";
    dropIcon.style.color  = "";
  }

  // ── Browse click ──────────────────────────────────────────────────────────
  browseBtn.addEventListener("click", () => fileInput.click());
  dropZone.addEventListener("click", (e) => {
    if (e.target !== browseBtn) fileInput.click();
  });

  // ── File input change ─────────────────────────────────────────────────────
  fileInput.addEventListener("change", () => {
    const file = fileInput.files[0];
    if (file && isAllowed(file)) {
      showPreview(file);
    } else if (file) {
      showError(file);
    }
  });

  function showError(file) {
    if (file.size > MAX_SIZE) {
      alert("File too large. Maximum size is 16 MB.");
    } else {
      alert("Unsupported format. Please upload a PDF, DOCX, or TXT file.");
    }
    resetUpload();
  }

  // ── Clear button ──────────────────────────────────────────────────────────
  clearFile.addEventListener("click", (e) => {
    e.stopPropagation();
    resetUpload();
  });

  // ── Drag & Drop ───────────────────────────────────────────────────────────
  ["dragenter", "dragover"].forEach((evt) => {
    dropZone.addEventListener(evt, (e) => {
      e.preventDefault();
      dropZone.classList.add("dragover");
    });
  });

  ["dragleave", "dragend"].forEach((evt) => {
    dropZone.addEventListener(evt, () => {
      dropZone.classList.remove("dragover");
    });
  });

  dropZone.addEventListener("drop", (e) => {
    e.preventDefault();
    dropZone.classList.remove("dragover");
    const file = e.dataTransfer.files[0];
    if (file && isAllowed(file)) {
      // Assign to the real input via DataTransfer
      const dt = new DataTransfer();
      dt.items.add(file);
      fileInput.files = dt.files;
      showPreview(file);
    } else if (file) {
      showError(file);
    }
  });

  // ── Form submission ───────────────────────────────────────────────────────
  uploadForm.addEventListener("submit", (e) => {
    if (!fileInput.files[0]) {
      e.preventDefault();
      return;
    }

    // Show loading overlay
    loadingOverlay.style.display = "flex";

    // Animate button
    const btnContent = analyseBtn.querySelector(".btn-content");
    const btnLoader  = analyseBtn.querySelector(".btn-loader");
    btnContent.style.display = "none";
    btnLoader.style.display  = "flex";
    analyseBtn.disabled      = true;

    // Progress bar animation (visual only)
    const progressWrap = document.getElementById("uploadProgress");
    const progressFill = document.getElementById("progressFill");
    const progressLabel = document.getElementById("progressLabel");
    progressWrap.style.display = "block";

    let prog = 0;
    const interval = setInterval(() => {
      prog += Math.random() * 8;
      if (prog > 92) prog = 92;
      progressFill.style.width = prog + "%";
    }, 200);

    // Animate loading steps
    const steps = ["lstep1", "lstep2", "lstep3", "lstep4"];
    const icons = ["bi-check-circle-fill", "bi-check-circle-fill", "bi-check-circle-fill", "bi-check-circle-fill"];
    let stepIdx = 0;

    const stepInterval = setInterval(() => {
      if (stepIdx > 0) {
        const prev = document.getElementById(steps[stepIdx - 1]);
        prev.classList.remove("active");
        prev.classList.add("done");
        prev.querySelector("i").className = `bi ${icons[stepIdx - 1]}`;
      }
      if (stepIdx < steps.length) {
        const cur = document.getElementById(steps[stepIdx]);
        cur.classList.add("active");
      }
      stepIdx++;
      if (stepIdx >= steps.length) clearInterval(stepInterval);
    }, 800);

    // Clean up on page unload
    window.addEventListener("beforeunload", () => {
      clearInterval(interval);
      clearInterval(stepInterval);
    });
  });

})();
