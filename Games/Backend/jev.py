import requests
import os
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("FEEDBACK_API_KEY")
JEV_URL = "https://ai.hackclub.com/proxy/v1/jev/systemone"

def classify_feedback(feedback):
    if not API_KEY:
        raise ValueError("No API key could be found.")
    response = requests.post(
        JEV_URL,
        headers={
            "Authorization": f"Bearer {API_KEY}",
            "Content-Type": "application/json"
        },
        json={
            "model": "jev-latest",
            "state": feedback,
            "questions": {
                "feedback_type": {
                    "type": "choice",
                    "instructions": ("Determine whether this submission is genuine feedback about the game or spam."
                                     "Accept feedback regardless of language, spelling, grammar or writing style."
                                     "Short messages and simple opinions are valid feedback."
                                     "Do not classify something as spam merely because it is written in another language."),
                    "criteria": {
                        "SUGGESTION": "Genuine feedback or suggestions about the game. Can be in any language. Short submissions are valid. ",
                        "PRAISE": "Positive opinions, compliments, expressions of enjoyment, appreciation or thanks.",
                        "CRITICISM": "Negative opinions, complaints, bug reports and constructive criticism about the game.",
                        "SPAM": "Advertising, promotional links, unrelated commerical messages, gibberish, irrelevant messages, automated spam or meaningless submissions.",
                        "ABUSIVE": "Messages containing personal attacks, targeted harassment, threats, intimidation, discriminatory abuse or encouragement of harm directed at a person. This includes insults targeting the developer rather than criticising the game."
                    }
                }
            }
        },
        timeout=15
    )

    response.raise_for_status()
    result = response.json()
    return result["answers"]["feedback_type"]["choice"]