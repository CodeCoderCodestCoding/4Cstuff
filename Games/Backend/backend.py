from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from jev import classify_feedback
from database import initialise_database, save_feedback, record_download, get_download_count

app = Flask(__name__)
CORS(app, origins=["https://gentle-forest-786c.ethanscaria.workers.dev"])

limiter = Limiter(get_remote_address, app=app, default_limits=[])

@app.route("/")
def home():
    return "ONLINE"

@app.route("/feedback", methods=["POST"])
@limiter.limit("5 per minute; 20 per hour")
def feedback():
    data = request.get_json(silent=True)

    if not data or not isinstance(data, dict) or not isinstance(data.get("feedback"), str):
        return jsonify({"error": "Invalid feedback submission."}), 400

    feedback_text = data["feedback"].strip()

    if not feedback_text or len(feedback_text) > 2000:
        return jsonify({"error": "Feedback must be between 1 and 2000 characters."}), 400

    try: 
        classification = classify_feedback(feedback_text)
        save_feedback("TBHGE", feedback_text, classification)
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

initialise_database()
if __name__ == "__main__":
    app.run(debug=True)
        