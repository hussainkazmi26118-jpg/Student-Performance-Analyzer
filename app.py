from pathlib import Path
import json
from flask import Flask, jsonify, render_template, request

BASE_DIR = Path(__file__).resolve().parent
MODEL_PATH = BASE_DIR / "model.json"

app = Flask(__name__)

def load_model():
    if not MODEL_PATH.exists():
        raise FileNotFoundError(
            "model.json is missing. Put model.json in the project root folder."
        )
    with MODEL_PATH.open("r", encoding="utf-8") as file:
        data = json.load(file)

    required = ["input_features", "categorical_features", "numerical_features",
                "categories", "encoded_feature_names", "tree", "performance_categories"]
    missing = [key for key in required if key not in data]
    if missing:
        raise ValueError("model.json is missing required sections: " + ", ".join(missing))

    tree = data["tree"]
    for key in ["children_left", "children_right", "feature", "threshold", "value"]:
        if key not in tree:
            raise ValueError(f"model.json tree is missing '{key}'.")
    lengths = {len(tree[key]) for key in
               ["children_left", "children_right", "feature", "threshold", "value"]}
    if len(lengths) != 1:
        raise ValueError("The decision tree arrays in model.json have different lengths.")
    return data

MODEL = load_model()

def performance_category(score):
    bands = MODEL["performance_categories"]
    if score <= bands["needs_improvement"][1]:
        return "Needs Improvement"
    if score <= bands["average"][1]:
        return "Average"
    if score <= bands["good"][1]:
        return "Good"
    return "Excellent"

def make_encoded_vector(payload):
    features = MODEL["input_features"]
    categorical = MODEL["categorical_features"]
    numerical = MODEL["numerical_features"]
    categories = MODEL["categories"]
    encoded_names = MODEL["encoded_feature_names"]

    missing = [name for name in features if name not in payload or payload[name] is None or str(payload[name]).strip() == ""]
    if missing:
        raise ValueError("Please complete all fields: " + ", ".join(missing))

    vector = [0.0] * len(encoded_names)

    # Match the exact OneHotEncoder feature names and category order from model.json.
    for feature in categorical:
        selected = str(payload[feature]).strip()
        if selected not in categories[feature]:
            raise ValueError(f"Invalid value for {feature}. Please choose one of the listed options.")
        encoded_name = f"categorical__{feature}_{selected}"
        try:
            index = encoded_names.index(encoded_name)
        except ValueError:
            raise ValueError(f"Could not find encoded category '{encoded_name}' in model.json.")
        vector[index] = 1.0

    for feature in numerical:
        try:
            value = float(payload[feature])
        except (TypeError, ValueError):
            raise ValueError(f"{feature} must be a number.")
        if not 0 <= value <= 100:
            raise ValueError(f"{feature} must be between 0 and 100.")
        encoded_name = f"numerical__{feature}"
        try:
            index = encoded_names.index(encoded_name)
        except ValueError:
            raise ValueError(f"Could not find numerical feature '{encoded_name}' in model.json.")
        vector[index] = value

    return vector

def predict_from_tree(vector):
    tree = MODEL["tree"]
    node = 0
    max_steps = len(tree["feature"]) + 1

    for _ in range(max_steps):
        feature_index = int(tree["feature"][node])
        # sklearn uses -2 for leaf nodes.
        if feature_index < 0:
            return float(tree["value"][node])

        if feature_index >= len(vector):
            raise ValueError("Model tree refers to a feature outside the encoded input vector.")

        if vector[feature_index] <= float(tree["threshold"][node]):
            node = int(tree["children_left"][node])
        else:
            node = int(tree["children_right"][node])

        if node < 0 or node >= len(tree["feature"]):
            raise ValueError("Invalid child node in model.json.")

    raise ValueError("Prediction stopped unexpectedly; please check model.json.")

@app.get("/")
def home():
    return render_template("index.html", model_info=MODEL)

@app.get("/api/health")
def health():
    return jsonify({"status": "ok", "project": MODEL.get("project", "Student Performance Analyzer")})

@app.get("/api/model-info")
def model_info():
    return jsonify({
        "model_type": MODEL.get("model_type"),
        "target": MODEL.get("target"),
        "evaluation": MODEL.get("evaluation", {}),
        "performance_categories": MODEL["performance_categories"],
        "categories": MODEL["categories"],
        "input_features": MODEL["input_features"]
    })

@app.post("/api/predict")
def predict():
    payload = request.get_json(silent=True)
    if not isinstance(payload, dict):
        return jsonify({"error": "Please send prediction inputs in JSON format."}), 400

    try:
        vector = make_encoded_vector(payload)
        score = predict_from_tree(vector)
        score = max(0.0, min(100.0, score))
        return jsonify({
            "predicted_math_score": round(score, 2),
            "category": performance_category(score),
            "model_type": MODEL.get("model_type"),
            "evaluation": MODEL.get("evaluation", {})
        })
    except ValueError as exc:
        return jsonify({"error": str(exc)}), 400
    except Exception:
        app.logger.exception("Prediction failed")
        return jsonify({"error": "Prediction could not be completed. Check the model file and try again."}), 500

if __name__ == "__main__":
    # Debug is disabled by default for safer local use.
    app.run(host="127.0.0.1", port=5000, debug=False)
