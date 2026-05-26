import requests
import os
import json

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")  

def get_nearby_clinics(lat, lon):
    """
    Fetch nearby hospitals/clinics using Google Places API.
    """
    url = f"https://maps.googleapis.com/maps/api/place/nearbysearch/json"
    params = {
        "key": GOOGLE_API_KEY,
        "location": f"{lat},{lon}",
        "radius": 5000,  # 5 km radius
        "type": "hospital"
    }
    try:
        response = requests.get(url, params=params)
        data = response.json()
        clinics = []
        for place in data.get("results", []):
            clinics.append({
                "name": place.get("name"),
                "address": place.get("vicinity")
            })
        return clinics
    except Exception as e:
        return [{"name": "No clinics found", "address": str(e)}]

def get_ai_response(user_input, clinics=[]):
    OPENROUTER_API_KEY = os.getenv("OPENAI_API_KEY")
    if not OPENROUTER_API_KEY:
        return {"error": "Missing OpenRouter API key"}

    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENROUTER_API_KEY}",
        "Content-Type": "application/json",
    }

    # Add real clinic info to prompt
    clinics_text = ""
    if clinics:
        clinics_text = "Here are nearby clinics:\n" + "\n".join(
            [f"{c['name']} - {c['address']}" for c in clinics]
        )

    system_prompt = (
        "You are a professional AI health assistant. "
        "Respond strictly in JSON format with keys: doctor_to_consult, otc_remedies (array), "
        "lifestyle_advice (array), risk_level, emergency_alerts, clarifying_questions (array), "
        "nearby_clinics (array of objects with name and address). "
        "Use the following nearby clinics in your response:\n" + clinics_text
    )

    payload = {
        "model": "openai/gpt-4o",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_input}
        ],
        "temperature": 0.7,
        "max_tokens": 500
    }

    try:
        response = requests.post(url, headers=headers, json=payload)
        if response.status_code != 200:
            return {"error": f"API Error: {response.status_code}", "details": response.text}

        data = response.json()
        ai_text = data["choices"][0]["message"]["content"]

        ai_text = ai_text.strip()
        if ai_text.startswith("```json"):
            ai_text = ai_text[7:]
        if ai_text.endswith("```"):
            ai_text = ai_text[:-3]

        try:
            structured_data = json.loads(ai_text)
            return structured_data
        except Exception as e:
            return {"reply": ai_text, "error": f"Failed to parse AI JSON: {str(e)}"}

    except Exception as e:
        return {"error": str(e)}

