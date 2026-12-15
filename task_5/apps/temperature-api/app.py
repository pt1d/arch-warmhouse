from flask import Flask, request, jsonify
import psycopg2
import random
import os
import time

app = Flask(__name__)

DB_HOST = os.getenv('DB_HOST', 'localhost')
DB_PORT = os.getenv('DB_PORT', '5432')
DB_NAME = os.getenv('DB_NAME', 'smarthome')
DB_USER = os.getenv('DB_USER', 'postgres')
DB_PASSWORD = os.getenv('DB_PASSWORD', 'postgres')


def get_db_connection():
    return psycopg2.connect(
        host=DB_HOST,
        port=DB_PORT,
        dbname=DB_NAME,
        user=DB_USER,
        password=DB_PASSWORD
    )


def get_location_by_sensor_id(sensor_id):
    mapping = {
        "1": "Living Room",
        "2": "Bedroom",
        "3": "Kitchen",
    }
    return mapping.get(sensor_id, "Unknown")


def get_sensor_id_by_location(location):
    mapping = {
        "Living Room": "1",
        "Bedroom": "2",
        "Kitchen": "3",
    }
    return mapping.get(location, "0")


@app.route('/temperature', methods=['GET'])
def get_temperature():
    """
    Возвращает рандомное значение температуры
    Параметры запроса:
      - location: название комнаты (Living Room / Bedroom / Kitchen)
      - sensorId: идентификатор сенсора (1 / 2 / 3)
    Если один из параметров не передан, он вычисляется из второго
    """
    location = request.args.get('location', '').strip()
    sensor_id = request.args.get('sensorId', '').strip()

    # Если не указан location, определяем его по sensorId
    if not location:
        location = get_location_by_sensor_id(sensor_id)

    # Если не указан sensorId, определяем его по location
    if not sensor_id:
        sensor_id = get_sensor_id_by_location(location)

    temperature = round(random.uniform(15.0, 30.0), 1)

    return jsonify({
        'location': location,
        'sensorId': sensor_id,
        'temperature': temperature,
        'unit': '°C',
        'timestamp': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
    })


@app.route('/sensors', methods=['POST'])
def create_sensor():
    """
    Создание нового сенсора
    Ожидаемое тело запроса:
    {
        "name": "Датчик гостиной",
        "type": "temperature",
        "location": "Living Room"
    }
    """
    data = request.get_json(silent=True)
    if not data:
        return jsonify({'error': 'Request body must be valid JSON'}), 400

    name = data.get('name')
    sensor_type = data.get('type', 'temperature')
    location = data.get('location')

    if not name or not location:
        return jsonify({'error': 'Fields "name" and "location" are required'}), 400

    try:
        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute(
            """
            INSERT INTO sensors (name, type, location, value, unit, status)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING id, name, type, location, value, unit, status, last_updated, created_at
            """,
            (name, sensor_type, location, 0.0, '°C', 'active'),
        )

        row = cur.fetchone()
        conn.commit()
        cur.close()
        conn.close()

        return jsonify({
            'id': row[0],
            'name': row[1],
            'type': row[2],
            'location': row[3],
            'value': row[4],
            'unit': row[5],
            'status': row[6],
            'lastUpdated': row[7].isoformat(),
            'createdAt': row[8].isoformat(),
        }), 201
    except psycopg2.Error as e:
        return jsonify({'error': 'Database error', 'details': str(e)}), 500


@app.route('/sensors', methods=['GET'])
def get_all_sensors():
    try:
        conn = get_db_connection()
        cur = conn.cursor()

        cur.execute(
            """
            SELECT id, name, type, location, value, unit, status, last_updated, created_at
            FROM sensors
            ORDER BY created_at DESC
            """
        )
        rows = cur.fetchall()

        cur.close()
        conn.close()

        result = []
        for row in rows:
            # Генерируем новое случайное значение температуры для каждого сенсора
            random_value = round(random.uniform(15.0, 30.0), 1)

            result.append({
                'id': row[0],
                'name': row[1],
                'type': row[2],
                'location': row[3],
                'value': random_value,
                'unit': row[5],
                'status': row[6],
                'lastUpdated': time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()),
                'createdAt': row[8].isoformat(),
            })

        return jsonify(result)

    except psycopg2.Error as e:
        return jsonify({'error': 'Database error', 'details': str(e)}), 500


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=8081, debug=False)