"""
app.py
─────────────────────────────────────────────────────────────────────────────
AI Content Detection and Scoring System – Flask Backend
─────────────────────────────────────────────────────────────────────────────
Routes:
  GET  /            → Upload page (index.html)
  POST /upload      → File upload + prediction → result.html
  GET  /api/status  → Model readiness JSON
  GET  /api/metrics → Training metrics JSON
─────────────────────────────────────────────────────────────────────────────
"""

import os
import json
import uuid
import traceback

from flask import Flask, render_template, request, jsonify, redirect, url_for

from utils.preprocess import extract_features
from utils.pdf_reader  import extract_text_from_pdf
from utils.docx_reader import extract_text_from_docx
from utils.txt_reader  import extract_text_from_txt
from model.predictor   import predict_text, predict_sentences, model_is_ready

# ─── App configuration ────────────────────────────────────────────────────────
BASE_DIR      = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
ALLOWED_EXTS  = {"pdf", "docx", "txt"}
MAX_CONTENT_LENGTH = 16 * 1024 * 1024   # 16 MB

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app = Flask(__name__)
app.config["UPLOAD_FOLDER"]      = UPLOAD_FOLDER
app.config["MAX_CONTENT_LENGTH"] = MAX_CONTENT_LENGTH
app.secret_key = os.environ.get("SECRET_KEY", "ai-detector-secret-2024")


# ─── Helpers ──────────────────────────────────────────────────────────────────
def allowed_file(filename: str) -> bool:
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTS


def get_extension(filename: str) -> str:
    return filename.rsplit(".", 1)[1].lower() if "." in filename else ""


def extract_text(file_path: str, ext: str) -> str:
    """Dispatch text extraction based on file extension."""
    if ext == "pdf":
        return extract_text_from_pdf(file_path)
    elif ext == "docx":
        return extract_text_from_docx(file_path)
    elif ext == "txt":
        return extract_text_from_txt(file_path)
    else:
        raise ValueError(f"Unsupported file type: .{ext}")


def cleanup_file(path: str):
    """Silently delete a temporary upload."""
    try:
        if os.path.exists(path):
            os.remove(path)
    except Exception:
        pass


# ─── Routes ───────────────────────────────────────────────────────────────────
@app.route("/")
def index():
    """Home / upload page."""
    ready = model_is_ready()
    return render_template("index.html", model_ready=ready)


@app.route("/upload", methods=["POST"])
def upload():
    """Handle file upload, extract text, run predictions, render results."""

    # ── Validate request ──────────────────────────────────────────────────
    if "file" not in request.files:
        return render_template("index.html", error="No file included in the request.", model_ready=model_is_ready())

    file = request.files["file"]

    if file.filename == "":
        return render_template("index.html", error="No file selected.", model_ready=model_is_ready())

    if not allowed_file(file.filename):
        return render_template(
            "index.html",
            error=f"Unsupported file type. Please upload a PDF, DOCX, or TXT file.",
            model_ready=model_is_ready(),
        )

    # ── Save to uploads folder with unique name ───────────────────────────
    ext      = get_extension(file.filename)
    safe_name = f"{uuid.uuid4().hex}.{ext}"
    save_path = os.path.join(app.config["UPLOAD_FOLDER"], safe_name)
    file.save(save_path)

    try:
        # ── Extract text ──────────────────────────────────────────────────
        text = extract_text(save_path, ext)

        if not text or len(text.strip()) < 50:
            return render_template(
                "index.html",
                error="The file contains too little text to analyse (minimum 50 characters).",
                model_ready=model_is_ready(),
            )

        # ── Run ML prediction ─────────────────────────────────────────────
        if not model_is_ready():
            return render_template(
                "index.html",
                error="Model not trained yet. Run: python model/train_model.py",
                model_ready=False,
            )

        result          = predict_text(text)
        sentence_results = predict_sentences(text, overall_ai_prob=result["raw_ai_prob"])
        features        = extract_features(text)

        # ── Compute sentence-level summary ────────────────────────────────
        ai_sentence_count    = sum(1 for s in sentence_results if s["label"] == "ai")
        human_sentence_count = sum(1 for s in sentence_results if s["label"] == "human")

        # ── Word count (truncate preview to 500 words) ────────────────────
        words        = text.split()
        word_count   = len(words)
        text_preview = " ".join(words[:500]) + ("…" if word_count > 500 else "")

        return render_template(
            "result.html",
            filename=file.filename,
            file_type=ext.upper(),
            text_preview=text_preview,
            word_count=word_count,
            char_count=len(text),
            result=result,
            sentence_results=sentence_results,
            ai_sentence_count=ai_sentence_count,
            human_sentence_count=human_sentence_count,
            features=features,
        )

    except Exception as exc:
        traceback.print_exc()
        return render_template(
            "index.html",
            error=f"Error processing file: {str(exc)}",
            model_ready=model_is_ready(),
        )
    finally:
        cleanup_file(save_path)


# ─── API Endpoints ────────────────────────────────────────────────────────────
@app.route("/api/status")
def api_status():
    """JSON health-check endpoint."""
    return jsonify({
        "status": "ok",
        "model_ready": model_is_ready(),
        "supported_formats": list(ALLOWED_EXTS),
    })


@app.route("/api/metrics")
def api_metrics():
    """Return training metrics if available."""
    metrics_path = os.path.join(BASE_DIR, "model", "metrics.json")
    if os.path.exists(metrics_path):
        with open(metrics_path) as f:
            return jsonify(json.load(f))
    return jsonify({"error": "Metrics not found. Train the model first."}), 404


@app.route("/api/predict", methods=["POST"])
def api_predict():
    """JSON API: POST raw text, receive prediction."""
    data = request.get_json(silent=True) or {}
    text = data.get("text", "").strip()

    if not text:
        return jsonify({"error": "No text provided."}), 400
    if not model_is_ready():
        return jsonify({"error": "Model not ready."}), 503

    result = predict_text(text)
    return jsonify(result)


# ─── Error handlers ───────────────────────────────────────────────────────────
@app.errorhandler(413)
def too_large(e):
    return render_template(
        "index.html",
        error="File too large. Maximum allowed size is 16 MB.",
        model_ready=model_is_ready(),
    ), 413


@app.errorhandler(404)
def not_found(e):
    return redirect(url_for("index"))


# ─── Entry point ──────────────────────────────────────────────────────────────
if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug = os.environ.get("FLASK_ENV", "production") == "development"
    print(f"\n🚀  AI Content Detector running on http://localhost:{port}\n")
    app.run(host="0.0.0.0", port=port, debug=debug)
