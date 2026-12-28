from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from jev import classify_feedback
from database import initialise_database, save_feedback, record_download, get_download_count
import os
import hmac
from datetime import timedelta
from flask import session, render_template, abort, redirect, url_for
from dotenv import load_dotenv
from PIL import Image
from io import BytesIO

load_dotenv()

def validate_image(file):
    try:
        image = Image.open(BytesIO(file.read()))
        image.verify()
        file.seek(0)
        image = Image.open(BytesIO(file.read()))
        if image.format not in ["JPEG", "PNG", "WEBP"]:
            return False
        file.seek(0)
        return True
    except Exception:
        file.seek(0)
        return False
def sanitise_image(file):
    try:
        image = Image.open(file)
        image.load()
        if image.format not in ["JPEG", "PNG", "WEBP"]:
            return None
        output = BytesIO()
        image.save(output, format=image.format)
        output.seek(0)
        return output
    except Exception:
        return None

app = Flask(__name__)
CORS(app, origins=["https://gentle-forest-786c.ethanscaria.workers.dev"])
app.config["MAX_CONTENT_LENGTH"] = 20 * 1024 * 1024
app.config["SECRET_KEY"] = os.environ["SECRET_KEY"]
app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SECURE"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"
app.config["PERMANENT_SESSION_LIFETIME"] = timedelta(minutes=30)

limiter = Limiter(get_remote_address, app=app, default_limits=[])

@app.route("/")
def home():
    return "ONLINE"

@app.route("/feedback", methods=["POST"])
@limiter.limit("5 per minute; 20 per hour")
def feedback():
    feedback = request.form.get("feedback")
    if not isinstance(feedback, str):
        return jsonify({"error": "Invalid feedback submission."}), 400
    if not feedback or len(feedback) > 2000:
        return jsonify({"error": "Feedback must be between 1 and 2000 characters."}), 400

    MAX_FILE_SIZE = 5 * 1024 * 1024
    images = request.files.getlist("images")
    for image in images:
        image.seek(0, 2)
        file_size = image.tell()
        image.seek(0)
        if file_size > MAX_FILE_SIZE:
            return jsonify({"error": f"{image.filename} exceeds the 5MB limit."}), 400
        valid_image = validate_image(image)
        if not valid_image:
            return jsonify({"error": f"{image.filename} could not be validated."}), 400
        clean_image = sanitise_image(image)
        if not clean_image:
            return jsonify({"error": f"{image.filename} contained unusual data and could not be processed."}), 400

    try: 
        classification = classify_feedback(feedback)
        save_feedback("TBHGE", feedback, classification)
        return jsonify({"classification": classification})
    
    except Exception:
        app.logger.exception("Feedback classification failed.")
        return jsonify({"error": "Unable to process feedback."}), 500

@app.route("/download/<game>", methods=["POST"])
def download(game):
    data = request.get_json(silent=True)

    if not data or not isinstance(data.get("visitor_id"), str):
        return jsonify({"error": "Invalid visitor ID."}), 400

    visitor_id = data["visitor_id"]

    if not visitor_id or len(visitor_id) > 100:
        return jsonify({"error": "Invalid visitor ID."}), 400

    record_download(game, visitor_id)

    return jsonify({"downloads": get_download_count(game)})

@app.route("/downloads/<game>", methods=["GET"])
def downloads(game):
    return jsonify({"downloads": get_download_count(game)})

@app.route("/easter-egg/unlock")
@limiter.limit("5 per minute")
def unlock_easter_egg():
    ticket = request.args.get("ticket", "")
    secret_ticket = os.environ["EASTER_EGG_TOKEN"]
    if not hmac.compare_digest(ticket, secret_ticket):
        abort(404)
    session["easter_egg_access"] = True
    session.permanent = True
    return redirect(url_for("easter_egg"))

@app.route("/easter-egg")
def easter_egg():
    if not session.get("easter_egg_access"):
        abort(404)
    return render_template("All Hallow's Language/hallowed.html")

initialise_database()
if __name__ == "__main__":
    app.run(debug=True)