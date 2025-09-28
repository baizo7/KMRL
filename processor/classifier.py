# processor/classifier.py
import os
import joblib
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

MODEL_DIR = "models"
MODEL_PATH = os.path.join(MODEL_DIR, "baseline.pkl")

def ensure_model():
    os.makedirs(MODEL_DIR, exist_ok=True)
    if not os.path.exists(MODEL_PATH):
        # if model does not exist, create a tiny fallback model
        # This makes prototype runnable. For real use, train with build_dataset + train.
        sample_texts = [
            "Invoice payment due amount ₹50000 vendor",
            "Track maintenance scheduled engineer contractor",
            "Employee leave policy HR circular training",
            "Safety incident report minor fire electrical panel"
        ]
        sample_labels = ["Finance", "Engineering", "HR", "Safety"]
        vec = TfidfVectorizer(max_features=2000)
        X = vec.fit_transform(sample_texts)
        clf = LogisticRegression(max_iter=1000)
        clf.fit(X, sample_labels)
        joblib.dump((vec, clf), MODEL_PATH)

def load_model():
    ensure_model()
    vec, clf = joblib.load(MODEL_PATH)
    return vec, clf

def predict_category(text: str):
    vec, clf = load_model()
    X = vec.transform([text])
    pred = clf.predict(X)[0]
    prob = max(clf.predict_proba(X)[0]) if hasattr(clf, "predict_proba") else None
    return pred, float(prob) if prob is not None else None

# NOTE: To upgrade to IndicBERT:
# - Fine-tune IndicBERT on your labeled dataset and replace predict_category with a HuggingFace pipeline call.
