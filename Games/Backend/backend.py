from flask import Flask, request, jsonify
from flask_cors import CORS
from jev import classify_feedback
from database import initialise_database, save_feedback

app = Flask(__name__)
CORS(app)

@app.route("/")
def home():
    return "ONLINE"

@app.route("/feedback", methods=["POST"])
def feedback():
    data = request.get_json(silent=True)
    if not data or not isinstance(data.get("feedback"), str):
        return jsonify({
            "error": "Invalid feedback submission."
        }), 400

    feedback_text = data["feedback"].strip()
    if not feedback_text or len(feedback_text) > 2000:
        return jsonify({
            "error": "Feedback must be between 1 and 2000 characters."
        }), 400

    try: 
        classification = classify_feedback(feedback_text)
        save_feedback("TBHGE", feedback_text, classification)
        return jsonify({
            "classification": classification
        })
    except Exception:
        app.logger.exception("Feedback classification failed.")
        return jsonify({
            "error": "Unable to process feedback."
        }), 500

if __name__ == "__main__":
    initialise_database()
    app.run(debug=True)
        