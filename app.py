from flask import Flask, render_template, request, jsonify
import requests

app = Flask(__name__)

OLLAMA_URL = "http://localhost:11434/api/generate"

# -------- MEMORY --------
chat_history = []

def save_memory(user, bot):
    chat_history.append({"user": user, "bot": bot})

def get_memory():
    return chat_history[-5:]


# -------- TOOLS --------
def fetch_jobs(query):
    return [
        "AI Engineer (₹10–20 LPA)",
        "Machine Learning Engineer",
        "Data Scientist",
        "Backend Developer (AI Systems)"
    ]

def fetch_skills():
    return [
        "Python",
        "Machine Learning",
        "Deep Learning",
        "LLMs",
        "System Design"
    ]


# -------- SYSTEM PROMPT --------
SYSTEM_PROMPT = """
You are an AI Career Agent.

Rules:
- Ask follow-up questions
- Give structured answers
- Use provided data if available
- Be concise and accurate
"""


# -------- LLaMA --------
def llama_generate(prompt):
    response = requests.post(OLLAMA_URL, json={
        "model": "llama3",
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.5,
            "top_p": 0.9,
            "num_predict": 200
        }
    })
    return response.json().get("response", "")


# -------- AGENT LOGIC --------
def agent(user_input):
    memory = get_memory()

    # Step 1: Tool decision
    if "job" in user_input.lower():
        tool_data = fetch_jobs(user_input)
    elif "skill" in user_input.lower():
        tool_data = fetch_skills()
    else:
        tool_data = None

    # Step 2: Build prompt
    prompt = f"""
{SYSTEM_PROMPT}

Conversation Memory:
{memory}

User: {user_input}

Tool Data:
{tool_data}

Assistant:
"""

    # Step 3: Generate response
    bot_reply = llama_generate(prompt).strip()

    # Step 4: Save memory
    save_memory(user_input, bot_reply)

    return bot_reply


# -------- ROUTES --------
@app.route("/")
def home():
    return render_template("index.html")


@app.route("/chat", methods=["POST"])
def chat():
    user_input = request.json.get("message")

    # Fast greeting
    if user_input.lower() in ["hi", "hello", "hey"]:
        return jsonify({"response": "Hi! 👋 I'm your AI Career Agent. How can I help you?"})

    try:
        response = agent(user_input)
        return jsonify({"response": response})

    except Exception as e:
        return jsonify({"response": "Error: " + str(e)})


if __name__ == "__main__":
    app.run(debug=True, port=5001, use_reloader=False)