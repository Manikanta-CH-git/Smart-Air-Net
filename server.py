from flask import Flask, request, jsonify
from db import insert_data, init_db

app = Flask(__name__)

# ✅ Create DB & Table on startup
init_db()

@app.route("/upload", methods=["POST"])
def upload_data():
    try:
        data = request.get_json()

        mq135 = float(data.get("mq135_raw", 0))
        temperature = float(data.get("temperature", 0))
        humidity = float(data.get("humidity", 0))
        aqi = float(data.get("aqi", 0))  # ✅ Get AQI from payload

        print("✅ Data Received:", mq135, temperature, humidity, aqi)

        # ✅ Insert AQI into DB
        insert_data(mq135, temperature, humidity, aqi)

        print("✅ Data stored to SQLite successfully!")
        return jsonify({"status": "success"}), 200

    except Exception as e:
        print("❌ Error storing data:", e)
        return jsonify({"status": "error", "message": str(e)}), 500


if __name__ == "__main__":
    print("🚀 Flask Server Running: Waiting for ESP32 Data...")
    app.run(host="0.0.0.0", port=5000)
