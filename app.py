from pathlib import Path
import threading
import webbrowser

import joblib
import pandas as pd
from flask import Flask, jsonify, render_template, request, make_response, send_file

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "model_files" / "Diabetes_Prediction_Model.joblib"
DATA_PATH = BASE_DIR / "model_files" / "diabetes.csv"

FEATURES = [
    "Pregnancies",
    "Glucose",
    "BloodPressure",
    "SkinThickness",
    "Insulin",
    "BMI",
    "DiabetesPedigreeFunction",
    "Age",
]
DISPLAY_NAMES = {
    "Pregnancies": "Pregnancies",
    "Glucose": "Glucose",
    "BloodPressure": "Blood Pressure",
    "SkinThickness": "Skin Thickness",
    "Insulin": "Insulin",
    "BMI": "BMI",
    "DiabetesPedigreeFunction": "Diabetes Pedigree Function",
    "Age": "Age",
}

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 12 * 1024 * 1024

model = joblib.load(MODEL_PATH)
dataset = pd.read_csv(DATA_PATH)


def predict_frame(frame: pd.DataFrame) -> pd.DataFrame:
    missing = [col for col in FEATURES if col not in frame.columns]
    if missing:
        raise ValueError("Missing columns: " + ", ".join(missing))

    clean = frame[FEATURES].copy()
    for col in FEATURES:
        clean[col] = pd.to_numeric(clean[col], errors="coerce")
    if clean.isnull().any().any():
        bad = [DISPLAY_NAMES[c] for c in FEATURES if clean[c].isnull().any()]
        raise ValueError("Please enter valid numbers for: " + ", ".join(bad))
    limits = {
        "Pregnancies": (0, 20),
        "Glucose": (1, 300),
        "BloodPressure": (1, 200),
        "SkinThickness": (1, 100),
        "Insulin": (1, 900),
        "BMI": (1, 80),
        "DiabetesPedigreeFunction": (0, 3),
        "Age": (1, 120),
    }
    for col, (minimum, maximum) in limits.items():
        if ((clean[col] < minimum) | (clean[col] > maximum)).any():
            raise ValueError(f"{DISPLAY_NAMES[col]} must be between {minimum} and {maximum}.")

    predictions = model.predict(clean)
    probabilities = model.predict_proba(clean)[:, 1] * 100
    result = clean.reset_index(drop=True)
    result["Prediction"] = ["Diabetes" if int(p) == 1 else "No Diabetes" for p in predictions]
    result["Diabetes Probability (%)"] = probabilities.round(2)
    return result


@app.get("/")
def home():
    return render_template("index.html")


@app.get("/batch-template")
def batch_template():
    return send_file(BASE_DIR / "batch_template.csv", as_attachment=True, download_name="diabetes_batch_template.csv")


@app.get("/api/summary")
def summary():
    return jsonify({
        "dataset_rows": int(len(dataset)),
        "dataset_columns": int(len(dataset.columns)),
        "model_name": "Logistic Regression",
        "test_accuracy": 70.78,
        "features": FEATURES,
        "positive_cases": int((dataset["Outcome"] == 1).sum()) if "Outcome" in dataset else None,
        "negative_cases": int((dataset["Outcome"] == 0).sum()) if "Outcome" in dataset else None,
    })


@app.get("/api/dataset")
def dataset_preview():
    return jsonify({
        "columns": list(dataset.columns),
        "rows": dataset.head(12).to_dict(orient="records"),
        "total": int(len(dataset)),
    })


@app.post("/api/predict")
def predict_one():
    payload = request.get_json(silent=True) or {}
    try:
        frame = pd.DataFrame([payload])
        result = predict_frame(frame).iloc[0]
        return jsonify({
            "prediction": result["Prediction"],
            "probability": float(result["Diabetes Probability (%)"]),
        })
    except Exception as exc:
        return jsonify({"error": str(exc)}), 400


@app.post("/api/predict-batch")
def predict_batch():
    try:
        if "file" in request.files and request.files["file"].filename:
            uploaded = request.files["file"]
            frame = pd.read_csv(uploaded)
        else:
            payload = request.get_json(silent=True) or {}
            rows = payload.get("rows", [])
            frame = pd.DataFrame(rows)
        if frame.empty:
            raise ValueError("Add at least one patient record.")
        if len(frame) > 5000:
            raise ValueError("Please upload no more than 5,000 patient records at once.")
        result = predict_frame(frame)
        return jsonify({
            "columns": list(result.columns),
            "rows": result.where(pd.notna(result), None).to_dict(orient="records"),
            "count": int(len(result)),
            "diabetes_count": int((result["Prediction"] == "Diabetes").sum()),
            "no_diabetes_count": int((result["Prediction"] == "No Diabetes").sum()),
        })
    except Exception as exc:
        return jsonify({"error": str(exc)}), 400


@app.post("/api/download-results")
def download_results():
    payload = request.get_json(silent=True) or {}
    rows = payload.get("rows", [])
    if not rows:
        return jsonify({"error": "There are no results to download."}), 400
    frame = pd.DataFrame(rows)
    response = make_response(frame.to_csv(index=False))
    response.headers["Content-Type"] = "text/csv; charset=utf-8"
    response.headers["Content-Disposition"] = 'attachment; filename="diabetes_prediction_results.csv"'
    return response


if __name__ == "__main__":
    # Open the browser after Flask has had a moment to start.
    threading.Timer(1.2, lambda: webbrowser.open("http://127.0.0.1:5000")).start()
    app.run(host="127.0.0.1", port=5000, debug=False)
