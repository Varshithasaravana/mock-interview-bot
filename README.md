# Mock Interview Bot

A Django web app where users practise interviews. AI generates role-specific
questions, scores each answer out of 10, gives feedback and a model answer,
and tracks progress over time.

## Features
- Signup / login (Django auth)
- AI-generated questions by role and difficulty
- AI scoring with a rubric, feedback and model answers
- Progress dashboard with SQL aggregation and a Chart.js score trend

## Tech stack
Python, Django, MySQL, Gemini API (google-genai), Chart.js

## How it works
1. The user picks a role and difficulty.
2. The app asks the LLM for 5 questions as JSON, then cleans and validates it.
3. The user answers; all answers go to the LLM in one batched call.
4. Scores are validated (0-10) and saved; prompt-injection defences are applied.

## Run locally
1. `python -m venv venv` and activate it
2. `pip install -r requirements.txt`
3. Create a MySQL database and a `.env` file (see `.env.example`)
4. `python manage.py migrate` then `python manage.py runserver`
