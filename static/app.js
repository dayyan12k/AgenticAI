// ── Tab switching ──────────────────────────────────────────────
document.querySelectorAll(".tab-btn").forEach(btn => {
    btn.addEventListener("click", () => {
        document.querySelectorAll(".tab-btn").forEach(b => b.classList.remove("active"));
        document.querySelectorAll(".tab-content").forEach(c => c.classList.add("hidden"));
        btn.classList.add("active");
        document.getElementById("tab-" + btn.dataset.tab).classList.remove("hidden");
    });
});

// ── Sub-tab switching ───────────────────────────────────────────
document.querySelectorAll(".subtab-btn").forEach(btn => {
    btn.addEventListener("click", () => {
        document.querySelectorAll(".subtab-btn").forEach(b => b.classList.remove("active"));
        document.querySelectorAll(".subtab-content").forEach(c => c.classList.add("hidden"));
        btn.classList.add("active");
        document.getElementById("subtab-" + btn.dataset.subtab).classList.remove("hidden");
    });
});

// ── Drag-and-drop for PDF drop zone ────────────────────────────
const dropZone = document.getElementById("drop-zone");
dropZone.addEventListener("dragover", e => { e.preventDefault(); dropZone.classList.add("drag-over"); });
dropZone.addEventListener("dragleave", () => dropZone.classList.remove("drag-over"));
dropZone.addEventListener("drop", e => {
    e.preventDefault();
    dropZone.classList.remove("drag-over");
    const file = e.dataTransfer.files[0];
    if (file) {
        // Assign to the hidden file input so ingestPDF() can read it
        const dt = new DataTransfer();
        dt.items.add(file);
        document.getElementById("pdf-file").files = dt.files;
        onFileChosen({ files: dt.files });
    }
});

// Update drop-zone label when a file is chosen via the file picker
function onFileChosen(input) {
    const label = document.getElementById("drop-label");
    label.textContent = input.files[0] ? input.files[0].name : "Click to select a PDF, or drag & drop it here";
}

// ── Helper: show status message ─────────────────────────────────
function setStatus(id, message, type) {
    // type: 'success' | 'error' | 'loading'
    const el = document.getElementById(id);
    el.textContent = message;
    el.className = "status-msg " + type;
}

// ── Ask the assistant ───────────────────────────────────────────
function askAssistant() {
    const query = document.getElementById("query").value.trim();
    if (!query) return;

    const responseBox = document.getElementById("response");
    responseBox.textContent = "Thinking...";
    responseBox.className = "loading";

    fetch("/ask", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ query })
    })
    .then(r => r.json())
    .then(data => {
        responseBox.textContent = data.response || data.error;
        responseBox.className = data.error ? "error" : "";
    })
    .catch(() => {
        responseBox.textContent = "Network error. Please try again.";
        responseBox.className = "error";
    });
}

// ── Ingest plain text / notes ───────────────────────────────────
function ingestText() {
    const text   = document.getElementById("ingest-text").value.trim();
    const source = document.getElementById("text-source").value.trim() || "user_text";

    if (!text) {
        setStatus("text-status", "Please enter some text before submitting.", "error");
        return;
    }

    setStatus("text-status", "Ingesting...", "loading");

    fetch("/ingest/text", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ text, source })
    })
    .then(r => r.json())
    .then(data => {
        if (data.error) {
            setStatus("text-status", "Error: " + data.error, "error");
        } else {
            setStatus("text-status", data.message, "success");
            document.getElementById("ingest-text").value = "";
            document.getElementById("text-source").value = "";
        }
    })
    .catch(() => setStatus("text-status", "Network error. Please try again.", "error"));
}

// ── Ingest PDF ──────────────────────────────────────────────────
function ingestPDF() {
    const fileInput = document.getElementById("pdf-file");
    const file = fileInput.files[0];

    if (!file) {
        setStatus("pdf-status", "Please select a PDF file first.", "error");
        return;
    }

    const formData = new FormData();
    formData.append("file", file);

    setStatus("pdf-status", "Uploading and processing PDF...", "loading");

    fetch("/ingest/pdf", { method: "POST", body: formData })
    .then(r => r.json())
    .then(data => {
        if (data.error) {
            setStatus("pdf-status", "Error: " + data.error, "error");
        } else {
            setStatus("pdf-status", data.message, "success");
            // Reset file input and label
            fileInput.value = "";
            document.getElementById("drop-label").textContent = "Click to select a PDF, or drag & drop it here";
        }
    })
    .catch(() => setStatus("pdf-status", "Network error. Please try again.", "error"));
}

function scheduleMeeting() {
    const query = document.getElementById("meeting-query").value.trim();
    const responseBox = document.getElementById("meeting-response");

    if (!query) {
        responseBox.innerText = "Please enter meeting details.";
        return;
    }

    responseBox.innerText = "Scheduling meeting...";
    responseBox.className = "loading";

    fetch("/schedule", {   // ✅ FINAL FIX
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({ query: query })
    })
    .then(res => res.json())
    .then(data => {
        responseBox.innerText = data.response || data.error;
        responseBox.className = data.error ? "error" : "success";
    })
    .catch(() => {
        responseBox.innerText = "Network error. Please try again.";
        responseBox.className = "error";
    });
}

function onEmailFileChosen(input) {
    const label = document.getElementById("email-drop-label");
    label.textContent = input.files[0] ? input.files[0].name : "Click to select an attachment (optional)";
}

function sendEmail() {
    const toEmail = document.getElementById("email-to").value.trim();
    const subject = document.getElementById("email-subject").value.trim();
    const body = document.getElementById("email-body").value.trim();
    const fileInput = document.getElementById("email-attachment");

    if (!toEmail || !subject || !body) {
        setStatus("email-status", "Please fill in all required fields (To, Subject, Body).", "error");
        return;
    }

    setStatus("email-status", "Sending email...", "loading");

    const formData = new FormData();
    formData.append("to_email", toEmail);
    formData.append("subject", subject);
    formData.append("body", body);

    if (fileInput.files[0]) {
        formData.append("attachment", fileInput.files[0]);
    }

    fetch("/send_email", {
        method: "POST",
        body: formData
    })
    .then(r => r.json())
    .then(data => {
        if (data.error) {
            setStatus("email-status", "Error: " + data.error, "error");
        } else {
            setStatus("email-status", data.response || "Email sent successfully!", "success");
            // Reset fields
            document.getElementById("email-to").value = "";
            document.getElementById("email-subject").value = "";
            document.getElementById("email-body").value = "";
            fileInput.value = "";
            document.getElementById("email-drop-label").textContent = "Click to select an attachment (optional)";
        }
    })
    .catch(() => setStatus("email-status", "Network error. Please try again.", "error"));
}