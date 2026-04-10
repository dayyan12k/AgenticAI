import os
import sys
from dotenv import load_dotenv
from flask import Flask, request, jsonify, render_template
from flask_cors import CORS

from backend.model import get_response
from backend.ingest_user_docs import ingest_text, ingest_pdf_bytes
from backend.agent import handle_query
from backend.email_tool import send_email_via_gmail

# -----------------------------
# Load environment variables
# -----------------------------
load_dotenv()

# -----------------------------
# Run ingestion script (optional)
# -----------------------------
os.system(f'"{sys.executable}" backend/ingest_data.py')

# -----------------------------
# Create Flask app
# -----------------------------
app = Flask(__name__)
CORS(app)

# -----------------------------
# Home route (HTML page)
# -----------------------------
@app.route("/")
def home():
    return render_template("index.html")

# -----------------------------
# ✅ RAG Query Endpoint
# -----------------------------
@app.route("/ask", methods=["POST"])
def ask_question():
    data = request.json
    user_query = data.get("query", "")

    if not user_query:
        return jsonify({"error": "Query cannot be empty"}), 400

    try:
        response = get_response(user_query)
        return jsonify({"response": response})
    except Exception as e:
        print("❌ RAG ERROR:", str(e))
        return jsonify({"error": str(e)}), 500


# -----------------------------
# ✅ Meeting Scheduling Endpoint
# -----------------------------
@app.route("/schedule", methods=["POST"])
def schedule_meeting_api():
    data = request.json
    user_query = data.get("query", "")

    if not user_query:
        return jsonify({"error": "Query cannot be empty"}), 400

    try:
        response = handle_query(user_query)
        return jsonify({"response": response})
    except Exception as e:
        print("❌ AGENT ERROR:", str(e))
        return jsonify({"error": str(e)}), 500


# -----------------------------
# Ingest route — plain text
# -----------------------------
@app.route("/ingest/text", methods=["POST"])
def ingest_text_endpoint():
    data = request.get_json(silent=True)
    if not data:
        return jsonify({"error": "Request body must be JSON."}), 400

    text = data.get("text", "").strip()
    if not text:
        return jsonify({"error": "'text' field is required"}), 400

    source = data.get("source", "user_text")

    try:
        chunk_count = ingest_text(text, source)
        return jsonify({
            "message": f"Ingested {chunk_count} chunk(s)",
            "chunks": chunk_count
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# -----------------------------
# Ingest route — PDF
# -----------------------------
@app.route("/ingest/pdf", methods=["POST"])
def ingest_pdf_endpoint():
    if "file" not in request.files:
        return jsonify({"error": "No file provided"}), 400

    file = request.files["file"]

    if not file.filename.endswith(".pdf"):
        return jsonify({"error": "Only PDF allowed"}), 400

    try:
        pdf_bytes = file.read()
        chunk_count = ingest_pdf_bytes(pdf_bytes, file.filename)

        return jsonify({
            "message": f"Ingested {chunk_count} chunk(s)",
            "chunks": chunk_count
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# -----------------------------
# ✅ Send Email Endpoint
# -----------------------------
@app.route("/send_email", methods=["POST"])
def send_email_endpoint():
    to_email = request.form.get("to_email", "").strip()
    subject = request.form.get("subject", "").strip()
    body = request.form.get("body", "").strip()

    if not to_email or not subject or not body:
        return jsonify({"error": "Missing required fields (to_email, subject, body)"}), 400

    attachment_bytes = None
    attachment_filename = None

    if "attachment" in request.files:
        file = request.files["attachment"]
        if file.filename:
            attachment_bytes = file.read()
            attachment_filename = file.filename

    try:
        response = send_email_via_gmail(to_email, subject, body, attachment_bytes, attachment_filename)
        if "Failed" in response:
            return jsonify({"error": response}), 500
        return jsonify({"response": response})
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"error": str(e)}), 500


# -----------------------------
# Run app
# -----------------------------
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=True)