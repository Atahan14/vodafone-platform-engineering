import os
import json
import urllib.request

MODEL = "gemini-3.1-flash-lite"

URL = (
    "https://generativelanguage.googleapis.com/v1beta/"
    "models/" + MODEL + ":generateContent"
)

def generate(prompt):
    payload = {
        "contents": [{
            "parts": [{"text": prompt}]
        }],
        "generationConfig": {
            "temperature": 0.1,
            "maxOutputTokens": 1024,
            "responseMimeType": "application/json"
        }
    }

    req = urllib.request.Request(
        URL,
        data=json.dumps(payload).encode(),
        headers={
            "Content-Type": "application/json",
            "x-goog-api-key": os.environ["GEMINI_API_KEY"]
        },
        method="POST"
    )

    with urllib.request.urlopen(req, timeout=60) as r:
        response = json.load(r)

    text = response["candidates"][0]["content"]["parts"][0]["text"]
    return json.loads(text)
