from flask import Flask, request, jsonify
from flask_cors import CORS
import json
import os

app = Flask(__name__)
CORS(app)

DATA_FILE = "data.json"

# Ensure JSON file exists and is valid
if not os.path.exists(DATA_FILE):
    with open(DATA_FILE, "w") as f:
        json.dump([], f)


def read_json_file():
    """Safely read JSON file"""
    try:
        with open(DATA_FILE, "r") as f:
            return json.load(f)
    except (json.JSONDecodeError, FileNotFoundError):
        return []


def write_json_file(data):
    """Safely write JSON file"""
    with open(DATA_FILE, "w") as f:
        json.dump(data, f, indent=4)


@app.route("/advisory", methods=["POST"])
def advisory():
    data = request.get_json(silent=True)

    if not data:
        return jsonify({"error": "Invalid or missing JSON data"}), 400

    crop = data.get("crop")
    stage = data.get("stage")
    weather = data.get("weather")

    if not crop or not stage or not weather:
        return jsonify({
            "error": "Required fields: crop, stage, weather"
        }), 400

    # RULE BASED ENGINE
    if stage == "sowing":
        message = "Apply light irrigation and organic manure."
    elif stage == "vegetative":
        message = "Moderate irrigation with nitrogen nutrients."
    elif stage == "flowering":
        if weather == "rainy":
            message = "Avoid irrigation. Disease risk high."
        else:
            message = "Normal irrigation and pest monitoring."
    elif stage == "harvest":
        message = "Reduce water and prepare for harvest."
    else:
        message = "Invalid crop stage provided."

    record = {
        "crop": crop,
        "stage": stage,
        "weather": weather,
        "advisory": message
    }

    records = read_json_file()
    records.append(record)
    write_json_file(records)

    return jsonify({
        "status": "success",
        "advisory": message
    }), 200


if __name__ == "__main__":
    app.run(debug=True)
