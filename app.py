from flask import Flask, request, jsonify
import yaml
import pandas as pd
from joblib import load
import os

app = Flask(__name__)

# Load config
with open("./config.yaml", "r") as f:
    config = yaml.safe_load(f)

MODEL_DIR = config.get("model_save_path", "./saved_model/")
TRAINING_CSV = config.get("dataset", {}).get("training_data_path", "./dataset/training_data.csv")

# Load feature columns from training dataset
train_df = pd.read_csv(TRAINING_CSV)
feature_cols = list(train_df.columns)
if "prognosis" in feature_cols:
    feature_cols = [c for c in feature_cols if c != "prognosis"]

# Load default model
DEFAULT_MODEL = os.path.join(MODEL_DIR, "random_forest.joblib")
model = None
if os.path.exists(DEFAULT_MODEL):
    try:
        model = load(DEFAULT_MODEL)
    except Exception as e:
        # Model can't be loaded (missing packages or incompatible sklearn)
        model = None



def build_input_df(symptom_map):
    # symptom_map: mapping of symptom->0/1 or list of symptom names
    if isinstance(symptom_map, list):
        present = set(symptom_map)
        row = [1 if c in present else 0 for c in feature_cols]
    elif isinstance(symptom_map, dict):
        row = [int(symptom_map.get(c, 0)) for c in feature_cols]
    else:
        raise ValueError("Invalid symptoms format")
    return pd.DataFrame([row], columns=feature_cols)


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


@app.route("/predict", methods=["POST"])
def predict():
    global model
    if model is None:
        return jsonify({"error": "Model not available on server"}), 500

    payload = request.get_json(force=True)
    if payload is None:
        return jsonify({"error": "JSON body required"}), 400

    # Accept either {"symptoms": [..]} or {"symptoms": {symptom:0/1}}
    symptoms = payload.get("symptoms") or payload.get("data")
    if symptoms is None:
        return jsonify({"error": "Missing 'symptoms' in request body"}), 400

    try:
        df = build_input_df(symptoms)
    except ValueError:
        return jsonify({"error": "Invalid symptoms format"}), 400

    preds = model.predict(df)
    # Return first prediction (single-row input supported)
    return jsonify({"prediction": preds[0]})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
