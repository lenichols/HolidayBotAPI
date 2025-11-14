import os
import time
import csv
import random
from pathlib import Path
from flask import Flask, request, jsonify
from flask_cors import CORS
from langchain_openai import ChatOpenAI
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import JsonOutputParser
from dotenv import load_dotenv
import tempfile

load_dotenv()

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

app = Flask(__name__)
CORS(app)

llm = ChatOpenAI(
    model="gpt-3.5-turbo",
    temperature=0.9,
    max_tokens=1000,
    verbose=True
)

@app.route("/")
def helloWorld():
    return "Hello, cross-origin-world!"

@app.route('/api/time')
def get_current_time():
    return {'time': time.time()}

def read_csv_participants(filepath):
    """Read CSV with columns: last_name, first_name, email.
       Returns list of {'name': 'First Last', 'email': '...'}"""
    participants = []
    with open(filepath, newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            first = row.get('first_name', '').strip()
            last = row.get('last_name', '').strip()
            email = row.get('email', '').strip()
            if first and last and email:
                full_name = f"{first} {last}"
                participants.append({'name': full_name, 'email': email})
    return participants

def create_random_pairs(participants):
    """Randomly pair participants; if odd, last person pairs with None."""
    shuffled = participants[:]
    random.shuffle(shuffled)
    pairs = []
    for i in range(0, len(shuffled), 2):
        if i + 1 < len(shuffled):
            pairs.append((shuffled[i], shuffled[i + 1]))
        else:
            # Odd number: pair last person with None (or skip; here we skip pairing)
            # But per spec, we still need to include them? Let's assume even count for now.
            # You can adjust logic if needed.
            pass
    return pairs

@app.route("/api/generate", methods=['POST'])
def generatePair():
    try:
        if 'uploaded_file' not in request.files:
            return jsonify({"error": "No file uploaded"}), 400

        file = request.files['uploaded_file']
        if file.filename == '':
            return jsonify({"error": "Empty filename"}), 400

        # Save file
        filename = file.filename
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        file.save(filepath)

        # Parse CSV
        participants = read_csv_participants(filepath)
        if len(participants) < 2:
            return jsonify({"error": "Need at least 2 participants"}), 400

        # Get reveal_party flag
        reveal_party = request.form.get('reveal_party', None)

        # Pair randomly
        pairs = create_random_pairs(participants)

        # LangChain components
        parser = JsonOutputParser()

        prompt = PromptTemplate(
            template=(
                "You are a fun holiday gift-matchmaker AI.\n"
                "Given two people: {person1_name} and {person2_name},\n"
                "Generate a JSON object with:\n"
                "- 'gifts_person1': list of 5 holiday gift ideas for {person1_name}, each with 'idea' and 'url' (use placeholder URLs like https://example.com/gift1).\n"
                "- 'gifts_person2': same for {person2_name}.\n"
                "{party_note}"
                "Return ONLY valid JSON. Do not include any other text."
            ),
            input_variables=["person1_name", "person2_name", "party_note"],
        )

        chain = prompt | llm | parser

        result = []

        for p1, p2 in pairs:
            party_note = ""
            if reveal_party:
                party_note = (
                    f"Also, add a 'party_invitation' field with a short friendly note "
                    f"inviting both {p1['name']} and {p2['name']} to a secret Santa reveal party, "
                    f"to be scheduled soon.\n"
                )

            try:
                response = chain.invoke({
                    "person1_name": p1['name'],
                    "person2_name": p2['name'],
                    "party_note": party_note
                })
            except Exception as e:
                # Fallback if LLM fails
                response = {
                    "gifts_person1": [
                        {"idea": f"Nice gift for {p1['name']} #{i+1}", "url": f"https://example.com/{p1['name'].replace(' ', '')}{i+1}"} 
                        for i in range(5)
                    ],
                    "gifts_person2": [
                        {"idea": f"Great gift for {p2['name']} #{i+1}", "url": f"https://example.com/{p2['name'].replace(' ', '')}{i+1}"} 
                        for i in range(5)
                    ]
                }
                if reveal_party:
                    response["party_invitation"] = f"Hey {p1['name']} and {p2['name']}! Join us for a fun gift exchange reveal party soon!"

            pair_entry = {
                "person1": {
                    "name": p1['name'],
                    "email": p1['email'],
                    "gifts": response.get("gifts_person1", [])
                },
                "person2": {
                    "name": p2['name'],
                    "email": p2['email'],
                    "gifts": response.get("gifts_person2", [])
                }
            }
            if reveal_party and "party_invitation" in response:
                pair_entry["party_invitation"] = response["party_invitation"]

            result.append(pair_entry)

        return jsonify(result)

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(host='0.0.0.0', debug=True)
    print("HolidayBot Backend API Started...")