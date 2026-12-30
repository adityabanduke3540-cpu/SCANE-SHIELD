
import os
import joblib

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from urllib.parse import urlparse


# -----------------------------
# PROJECT PATH
# -----------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


# -----------------------------
# LOAD ML MODELS
# -----------------------------

MESSAGE_MODEL_PATH = os.path.join(
    BASE_DIR, "scam_model_v2.pkl"
)

URL_MODEL_PATH = os.path.join(
    BASE_DIR, "url_model_v2_local.pkl"
)

try:
    message_model = joblib.load(MESSAGE_MODEL_PATH)
    url_model = joblib.load(URL_MODEL_PATH)

    print("Message ML Model Loaded Successfully")
    print("URL ML Model Loaded Successfully")

except Exception as e:
    raise RuntimeError(f"Model loading failed: {e}")


# -----------------------------
# FASTAPI APP
# -----------------------------

app = FastAPI(
    title="SCANE SHIELD AI Security API",
    description="ML-based Scam Message and Phishing URL Detection",
    version="2.0"
)


# -----------------------------
# CORS
# -----------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


# -----------------------------
# REQUEST MODELS
# -----------------------------

class MessageRequest(BaseModel):
    message: str


class URLRequest(BaseModel):
    url: str


# -----------------------------
# HOME ROUTE
# -----------------------------

@app.get("/")
def home():

    return {
        "status": "SCANE SHIELD ML API is running",
        "message_model": "scam_model_v2.pkl",
        "url_model": "url_model_v2_local.pkl",
        "version": "2.0"
    }


# -----------------------------
# MESSAGE SCANNER
# -----------------------------

@app.post("/scan")
def scan_message(request: MessageRequest):

    message = request.message.strip()

    if not message:
        raise HTTPException(
            status_code=400,
            detail="Please enter a message"
        )

    try:

        probabilities = message_model.predict_proba([message])[0]

        classes = list(message_model.classes_)

        scam_index = classes.index(1)
        scam_probability = float(probabilities[scam_index])

        percentage = round(scam_probability * 100, 2)

        if scam_probability >= 0.75:

            category = "SCAM"
            reason = "This message has strong scam indicators."

        elif scam_probability >= 0.40:

            category = "SUSPICIOUS"
            reason = "This message contains some suspicious patterns."

        else:

            category = "GENUINE"
            reason = "Low scam score. Still verify important messages."

        return {
            "category": category,
            "status": category,
            "scam_probability": percentage,
            "reason": reason,
            "note": "Prototype only. Always verify important messages independently."
        }

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"Message scanning failed: {str(e)}"
        )


# -----------------------------
# URL SCANNER
# -----------------------------

@app.post("/scan-url")
def scan_url(request: URLRequest):

    url = request.url.strip()

    if not url:
        raise HTTPException(
            status_code=400,
            detail="Please enter a URL"
        )

    try:

        # Add scheme when missing
        if not url.startswith(("http://", "https://")):
            url = "https://" + url

        parsed_url = urlparse(url)

        if not parsed_url.hostname:
            raise HTTPException(
                status_code=400,
                detail="Invalid URL format"
            )

        # Predict URL
        probabilities = url_model.predict_proba([url])[0]

        classes = list(url_model.classes_)

        phishing_index = classes.index(1)
        phishing_probability = float(
            probabilities[phishing_index]
        )

        percentage = round(
            phishing_probability * 100, 2
        )

        if phishing_probability >= 0.80:

            category = "PHISHING"
            reason = "This URL has strong phishing indicators."

        elif phishing_probability >= 0.40:

            category = "SUSPICIOUS"
            reason = "This URL contains suspicious patterns."

        else:

            category = "LOW_RISK"
            reason = "Low phishing score. This does not guarantee safety."

        return {
            "category": category,
            "status": category,
            "phishing_probability": percentage,
            "reason": reason,
            "note": "Prototype only. LOW_RISK does not guarantee that a URL is safe."
        }

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=f"URL scanning failed: {str(e)}"
        )
