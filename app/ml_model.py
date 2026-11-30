from pathlib import Path
import joblib

MODEL_PATH = Path(__file__).parent.parent / "model.pkl"

def load_model():
    return joblib.load(MODEL_PATH)

model = load_model()