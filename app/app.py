import sys
from pathlib import Path
from flask import Flask, jsonify, render_template, request

# Allow importing from src/
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR / "src"))

from agent import run_agent
from memory import ConversationMemory

app = Flask(__name__)
memory = ConversationMemory(max_turns=10)

DEFAULT_SESSION = "default_user"


@app.route("/", methods=["GET"])
def home():
    return render_template("index.html")


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "service": "AI Travel & Policy Assistant"}), 200


@app.route("/ask", methods=["POST"])
def ask():
    try:
        data = request.get_json(silent=True) or {}
        question = str(data.get("question", "")).strip()
        employee_id = str(data.get("employee_id", "")).strip() or None
        session_id = str(data.get("session_id", DEFAULT_SESSION)).strip() or DEFAULT_SESSION

        if not question:
            return jsonify({"error": "Please enter a question before submitting."}), 400

        history = memory.get_history(session_id)
        result = run_agent(question=question, employee_id=employee_id, history=history)

        answer = result.get("answer", "Sorry, I could not generate a response.")
        sources = result.get("sources", [])
        action_taken = result.get("action_taken", "rag")

        memory.add_message(session_id, "user", question)
        memory.add_message(session_id, "assistant", answer)

        return jsonify(
            {
                "answer": answer,
                "sources": sources,
                "action_taken": action_taken,
                "history": memory.get_history(session_id),
            }
        ), 200

    except Exception:
        return jsonify(
            {"error": "Something went wrong while processing your request. Please try again."}
        ), 500


@app.route("/clear", methods=["POST"])
def clear():
    data = request.get_json(silent=True) or {}
    session_id = str(data.get("session_id", DEFAULT_SESSION)).strip() or DEFAULT_SESSION
    memory.clear(session_id)
    return jsonify({"status": "cleared", "history": []}), 200


if __name__ == "__main__":
    app.run(debug=True, port=5000)