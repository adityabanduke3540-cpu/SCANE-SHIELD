
import pandas as pd
import pickle

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import Pipeline

# Sample training dataset
data = {
    "message": [
        "Hello how are you",
        "See you tomorrow at college",
        "Your class starts at 10 AM",
        "Your bank account needs urgent verification",
        "Click this unknown link to update your account",
        "You won a lottery prize claim now",
        "Pay registration fee to get this job",
        "Congratulations you won a free reward",
        "Your payment was successful",
        "Please share your OTP to receive money",
        "Meeting is scheduled for tomorrow",
        "Your KYC has expired click here immediately"
    ],

    "label": [
        "GENUINE",
        "GENUINE",
        "GENUINE",
        "SUSPICIOUS",
        "SUSPICIOUS",
        "SCAM",
        "SCAM",
        "SCAM",
        "GENUINE",
        "SCAM",
        "GENUINE",
        "SUSPICIOUS"
    ]
}

df = pd.DataFrame(data)

# Create ML pipeline
model = Pipeline([
    ("tfidf", TfidfVectorizer()),
    ("classifier", LogisticRegression(max_iter=1000))
])

# Train model
model.fit(df["message"], df["label"])

# Save trained model
with open("scam_model.pkl", "wb") as file:
    pickle.dump(model, file)

print("SCANE SHIELD model trained successfully!")
print("Model saved as scam_model.pkl")
