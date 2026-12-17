import random
from datetime import datetime, timezone
from flask import Flask, request, jsonify

app = Flask(__name__)

LOCATION_TO_SENSOR_ID = {
    "Living Room": "1",
    "Bedroom": "2",
    "Kitchen": "3"
}

SENSOR_ID_TO_LOCATION = {
    "1": "Living Room",
    "2": "Bedroom",
    "3": "Kitchen"
}


def generate_temperature_data(location: str, sensor_id: str) -> dict:
    value = round(random.uniform(18.0, 28.0), 2)

    if not location:
        location = SENSOR_ID_TO_LOCATION.get(sensor_id, "Unknown")

    if not sensor_id:
        sensor_id = LOCATION_TO_SENSOR_ID.get(location, "0")

    return {
        "value": value,
        "unit": "°C",
        "timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "location": location,
        "status": "active",
        "sensor_id": sensor_id,
        "sensor_type": "temperature",
        "description": f"Temperature sensor in {location}"
    }


@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({"status": "ok"}), 200


@app.route('/temperature', methods=['GET'])
def get_temperature_by_location():
    location = request.args.get('location', '')
    if not location:
        return jsonify({"error": "Location is required"}), 400

    data = generate_temperature_data(location, "")
    return jsonify(data), 200


@app.route('/temperature/<sensor_id>', methods=['GET'])
def get_temperature_by_id(sensor_id: str):
    if not sensor_id:
        return jsonify({"error": "Sensor ID is required"}), 400

    data = generate_temperature_data("", sensor_id)
    return jsonify(data), 200


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8081)