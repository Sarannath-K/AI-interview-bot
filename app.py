import json
import random
from flask import Flask, jsonify, request
from flask_cors import CORS
import os

# --- Basic Setup ---

# Initialize the Flask application
app = Flask(__name__)

# Enable CORS (Cross-Origin Resource Sharing)
# This is crucial to allow our frontend (running on a different port)
# to communicate with this backend.
CORS(app)


# --- Data Loading ---

# Function to load a JSON file
def load_json_data(filename):
    """Loads data from a JSON file, creating it if it doesn't exist."""
    if not os.path.exists(filename):
        # If the file doesn't exist, create it with an empty dictionary
        with open(filename, 'w') as f:
            json.dump({}, f)
        return {}
    try:
        with open(filename, 'r') as f:
            return json.load(f)
    except (json.JSONDecodeError, FileNotFoundError):
        # If the file is empty or corrupted, return an empty dictionary
        return {}

# Function to save data to a JSON file
def save_json_data(filename, data):
    """Saves a Python dictionary to a JSON file."""
    with open(filename, 'w') as f:
        json.dump(data, f, indent=4)

# Load questions and users data when the server starts
questions_data = load_json_data('questions.json')
users_data = load_json_data('users.json')


# --- API Endpoints (Routes) ---

# --- User Authentication Endpoints ---

@app.route('/register', methods=['POST'])
def register_user():
    """Registers a new user."""
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({"error": "Username and password are required"}), 400

    if username in users_data:
        return jsonify({"error": "Username already exists"}), 400

    # IMPORTANT: In a real application, you MUST hash passwords.
    # For this simple educational project, we are storing them as plain text.
    # Example of hashing:
    # from werkzeug.security import generate_password_hash
    # users_data[username] = generate_password_hash(password)
    users_data[username] = password
    save_json_data('users.json', users_data)
    
    return jsonify({"message": "User registered successfully"}), 201


@app.route('/login', methods=['POST'])
def login_user():
    """Logs in an existing user."""
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    if not username or not password:
        return jsonify({"error": "Username and password are required"}), 400

    stored_password = users_data.get(username)
    
    # IMPORTANT: In a real app, you would use check_password_hash(stored_password, password)
    if stored_password and stored_password == password:
        return jsonify({"message": "Login successful"}), 200
    else:
        return jsonify({"error": "Invalid username or password"}), 401


# --- Interview Endpoints ---

@app.route('/skills', methods=['GET'])
def get_skills():
    """Returns a list of all available skills."""
    if not questions_data:
        return jsonify({"error": "Question data not loaded"}), 500
    skills = list(questions_data.keys())
    return jsonify(skills)


@app.route('/questions/<string:skill>', methods=['GET'])
def get_questions(skill):
    """Returns a list of questions for a specific skill."""
    if not questions_data:
        return jsonify({"error": "Question data not loaded"}), 500
    skill_questions = questions_data.get(skill, [])
    if not skill_questions:
        return jsonify({"error": "Skill not found"}), 404
    
    # Return a shuffled copy so the order is different each time
    questions_copy = list(skill_questions)
    random.shuffle(questions_copy)
    return jsonify(questions_copy)


@app.route('/evaluate', methods=['POST'])
def evaluate_answer():
    """Evaluates a user's answer based on keyword matching."""
    if not questions_data:
        return jsonify({"error": "Question data not loaded"}), 500

    data = request.get_json()
    question_id = data.get('question_id')
    user_answer = data.get('answer', '').lower()
    skill = data.get('skill')

    if not all([question_id, user_answer, skill]):
        return jsonify({"error": "Missing data in request"}), 400

    question_list = questions_data.get(skill, [])
    # Find the specific question using its ID
    target_question = next((q for q in question_list if q['id'] == question_id), None)
    
    if not target_question:
        return jsonify({"error": "Question ID not found"}), 404

    required_keywords = target_question.get('keywords', [])
    # Check if all required keywords are present in the user's answer
    is_correct = all(keyword.lower() in user_answer for keyword in required_keywords)
    return jsonify({"correct": is_correct})


# --- Running the App ---

if __name__ == '__main__':
    # This makes the script runnable directly.
    # The server will run on http://127.0.0.1:5000
    # debug=True allows the server to auto-reload when you save changes.
    app.run(debug=True)

