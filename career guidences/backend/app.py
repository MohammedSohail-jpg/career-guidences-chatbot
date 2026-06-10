from __future__ import annotations

from pathlib import Path
from typing import Any

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

from chatbot import CareerChatbot
from database import (
    create_database,
    get_chat_history,
    get_db_connection,
    save_chat,
    save_recommendations,
    upsert_student,
)
from recommendation import RecommendationEngine


BASE_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = BASE_DIR / "frontend"
DATA_DIR = BASE_DIR / "data"


def create_app() -> Flask:
    app = Flask(__name__, static_folder=str(FRONTEND_DIR), static_url_path="")
    CORS(app)

    create_database()
    engine = RecommendationEngine(DATA_DIR / "careers.json")
    chatbot = CareerChatbot(engine)

    @app.errorhandler(404)
    def not_found(_: Exception):
        return jsonify({"error": "The requested resource was not found."}), 404

    @app.errorhandler(500)
    def server_error(error: Exception):
        app.logger.exception("Unexpected server error: %s", error)
        return jsonify({"error": "Something went wrong on the server."}), 500

    @app.get("/")
    def index():
        return send_from_directory(FRONTEND_DIR, "index.html")

    @app.post("/chat")
    def chat():
        payload: dict[str, Any] = request.get_json(silent=True) or {}
        message = str(payload.get("message", "")).strip()
        session_id = str(payload.get("session_id", "default")).strip() or "default"

        if not message:
            return jsonify({"error": "Message is required."}), 400

        result = chatbot.respond(message, session_id=session_id)
        student_id = None

        if result["profile"].get("has_profile_data"):
            student_id = upsert_student(result["profile"])

        if student_id and result.get("recommendations"):
            save_recommendations(student_id, result["recommendations"])

        save_chat(
            user_message=message,
            bot_response=result["response"],
            session_id=session_id,
            student_id=student_id,
        )

        return jsonify(result)

    @app.get("/careers")
    def careers():
        return jsonify({"careers": engine.careers})

    @app.get("/courses")
    def courses():
        courses_path = DATA_DIR / "courses.json"
        return jsonify({"courses": RecommendationEngine.load_json(courses_path)})

    @app.get("/history")
    def history():
        limit = request.args.get("limit", default=50, type=int)
        session_id = request.args.get("session_id", default=None, type=str)
        return jsonify({"history": get_chat_history(limit=limit, session_id=session_id)})

    @app.get("/health")
    def health():
        with get_db_connection() as conn:
            conn.execute("SELECT 1")
        return jsonify({"status": "ok"})

    return app


app = create_app()


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=True, use_reloader=False)
