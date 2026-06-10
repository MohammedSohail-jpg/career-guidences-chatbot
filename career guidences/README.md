# Career-Guidance-Chatbot

A production-ready career guidance chatbot built with Flask, SQLite, HTML, CSS, and JavaScript. The chatbot collects a student's qualification, interests, skills, and career goals, then recommends the top three matching careers with confidence scores, course suggestions, and required skills.

## Features

- Flask REST API with CORS enabled
- SQLite database for students, chat history, and recommendations
- Stateful chatbot conversation flow
- Career recommendation engine using interests, skills, and qualification
- Responsive ChatGPT-style frontend
- Loading animation, auto-scroll, and session-based context
- Pytest test suite

## Installation

```bash
pip install -r backend/requirements.txt
python backend/app.py
```

Open `http://127.0.0.1:5000` in your browser.

## Project Architecture

```text
Career-Guidance-Chatbot/
├── backend/
│   ├── app.py
│   ├── chatbot.py
│   ├── recommendation.py
│   ├── database.py
│   └── requirements.txt
├── frontend/
│   ├── index.html
│   ├── style.css
│   ├── script.js
│   └── assets/
├── data/
│   ├── careers.json
│   ├── courses.json
│   └── skills.json
├── database/
│   └── career_guidance.db
├── models/
│   └── career_model.pkl
├── templates/
│   └── chat.html
├── static/
├── docs/
├── tests/
├── README.md
└── .gitignore
```

## API Documentation

### GET `/`

Serves the chatbot frontend.

### POST `/chat`

Request:

```json
{
  "message": "I like programming and AI",
  "session_id": "browser-session-id"
}
```

Response:

```json
{
  "response": "Here are your top career recommendations...",
  "step": "recommend",
  "profile": {
    "name": "Student",
    "qualification": "B.Tech Computer Science",
    "interests": ["programming"],
    "skills": ["python"],
    "goals": "build technology",
    "has_profile_data": true
  },
  "recommendations": [
    {
      "career_name": "Software Engineer",
      "confidence_score": 86.67,
      "why": "Software Engineer fits because it aligns with your interests...",
      "suggested_courses": ["B.Tech Computer Science"],
      "required_skills": ["Python", "JavaScript"]
    }
  ]
}
```

### GET `/careers`

Returns all career records from `data/careers.json`.

### GET `/courses`

Returns all course mappings from `data/courses.json`.

### GET `/history`

Optional query parameters:

- `limit`: maximum records to return, default `50`
- `session_id`: filter chat history by session

### GET `/health`

Returns backend health status.

## Database Tables

- `students`: stores student name, qualification, interests, and skills
- `chat_history`: stores user messages, bot responses, session IDs, and timestamps
- `career_recommendations`: stores saved recommendations and confidence scores

## Running Tests

```bash
pytest
```

## Screenshots

Add screenshots of the chat interface, recommendation output, and mobile layout here after running the application.
