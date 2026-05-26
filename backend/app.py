from flask import Flask, request, jsonify
from services import get_ai_response
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

@app.route('/')
def home():
    return {"message": "Health AI Chatbot API is running"}

@app.route('/analyze_symptoms', methods=['POST'])
def analyze_symptoms():
    data = request.get_json()
    symptoms = data.get("symptoms", "")
    location = data.get("location", "") 

    if not symptoms:
        return jsonify({"error": "No symptoms provided"}), 400
    if not location:
        return jsonify({"error": "No location provided"}), 400

    user_input = f"Patient symptoms: {symptoms}\nLocation: {location}"

    result = get_ai_response(user_input)
    return jsonify(result)

if __name__ == "__main__":
    app.run(debug=True)
