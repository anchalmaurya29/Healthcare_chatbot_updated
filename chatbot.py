from flask import Flask, render_template, request, jsonify
import sqlite3
import datetime
import csv
app = Flask(__name__)

# -----------------------------
# Database Setup
# -----------------------------
def init_db():
    conn = sqlite3.connect("chat_history.db")
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS chats
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  user_message TEXT,
                  bot_response TEXT,
                  timestamp TEXT)''')
    conn.commit()
    conn.close()

init_db()  # Run once at startup


# -----------------------------
# Simple Bot Response Logic

# Load dataset into memory
health_data = {}
with open("health_data.csv", newline='', encoding='utf-8') as file:
    reader = csv.DictReader(file)
    for row in reader:
        health_data[row["Symptom"].lower()] = row["Advice"]

def chatbot_response(user_message):
    user_message = user_message.lower()
    user_words = set(user_message.split())

    # Try exact word match first
    for symptom in health_data:
        symptom_words = set(symptom.split())
        if symptom_words & user_words:
            return health_data[symptom]

    # Fallback to substring match (old logic)
    for symptom in health_data:
        if symptom in user_message:
            return health_data[symptom]

    # Default reply if nothing matches
    return "I'm still learning 🤖. Please consult a healthcare professional for accurate advice."



# -----------------------------
# Routes
# -----------------------------
@app.route("/")
def index():
    return render_template("index.html")  # main chat page


@app.route("/get", methods=["POST"])
def get_bot_response():
    user_message = request.json.get("message")

    # Generate bot reply
    bot_reply = chatbot_response(user_message)

    # Save chat to database
    conn = sqlite3.connect("chat_history.db")
    c = conn.cursor()
    c.execute("INSERT INTO chats (user_message, bot_response, timestamp) VALUES (?, ?, ?)",
              (user_message, bot_reply, datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
    conn.commit()
    conn.close()

    return jsonify({"response": bot_reply})


@app.route("/history")
def history():
    conn = sqlite3.connect("chat_history.db")
    c = conn.cursor()
    c.execute("SELECT user_message, bot_response, timestamp FROM chats ORDER BY id DESC")
    chats = c.fetchall()
    conn.close()
    return render_template("history.html", chats=chats)


# -----------------------------
# Run App
# -----------------------------
if __name__ == "__main__":
    app.run(debug=True)

