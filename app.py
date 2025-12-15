from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
from pymongo import MongoClient
import os

app = Flask(__name__)
CORS(app)

# ----------------------------
# OLLAMA CONFIG
# ----------------------------
OLLAMA_URL = "http://localhost:11434/api/generate"

# ----------------------------
# MONGODB CONFIG
# ----------------------------
MONGO_URI = "mongodb+srv://231801178_db_user:eqP4EgkpmU7t82vH@cluster0.emyyjvd.mongodb.net/?appName=Cluster0"

mongo = MongoClient(MONGO_URI)
db = mongo.chatbot_db
users = db.users
chats = db.chats

# ----------------------------
# ROUTES
# ----------------------------

@app.route("/")
def home():
    return "Backend running (Ollama + MongoDB)"

# ----------------------------
# SIGNUP
# ----------------------------
@app.route("/signup", methods=["POST"])
def signup():
    data = request.json
    username = data.get("username")
    password = data.get("password")

    if not username or not password:
        return jsonify({"error": "Missing fields"}), 400

    if users.find_one({"username": username}):
        return jsonify({"error": "User already exists"}), 400

    users.insert_one({
        "username": username,
        "password": password
    })

    return jsonify({"message": "Signup successful"})

# ----------------------------
# LOGIN
# ----------------------------
@app.route("/login", methods=["POST"])
def login():
    data = request.json
    username = data.get("username")
    password = data.get("password")

    user = users.find_one({
        "username": username,
        "password": password
    })

    if not user:
        return jsonify({"error": "Invalid credentials"}), 401

    return jsonify({"message": "Login successful", "user": username})

# ----------------------------
# CHAT
# ----------------------------
@app.route("/chat", methods=["POST"])
def chat():
    data = request.json
    username = data.get("username")
    user_msg = data.get("message")

    payload = {
        "model": "phi3",
        "prompt": user_msg,
        "stream": False,
        "options": {"num_predict": 120}
    }

    r = requests.post(OLLAMA_URL, json=payload)
    result = r.json()
    reply = result.get("response", "")

    chats.insert_one({
        "username": username,
        "user": user_msg,
        "bot": reply
    })

    return jsonify({"reply": reply})

# ----------------------------
# HISTORY
# ----------------------------
@app.route("/history/<username>")
def history(username):
    data = list(chats.find({"username": username}, {"_id": 0}))
    return jsonify(data)

# ----------------------------

if __name__ == "__main__":
    app.run(port=5000, debug=True)
