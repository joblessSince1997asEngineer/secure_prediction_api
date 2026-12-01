# 🛡️ Secure Prediction API

A production-grade, containerized Machine Learning API built with **FastAPI**. This project demonstrates modern backend architecture, secure authentication, database relationship modeling, and CI/CD pipelines.

## 🚀 Live Demo
*   **Frontend UI:** https://securepredictionapi.onrender.com
*   **Interactive API Docs (Swagger):** https://securepredictionapi.onrender.com/docs

## 🎯 Project Overview
This API serves a Machine Learning model (predicting student scores based on study hours, attendance, and previous grades). It is designed with a **"security-first"** and **"production-ready"** mindset, moving away from simple scripts to a modular, scalable architecture.

## ✨ Key Features & Security
*   **Secure Authentication:** Passwords are hashed using **Argon2**. API keys are hashed using **SHA-256** before being stored in the database. Raw keys are only shown once at signup.
*   **Rate Limiting:** Protects against Denial of Service (DoS) and brute-force attacks by limiting requests per user, returning standard `429 Too Many Requests` and `Retry-After` headers.
*   **Strict Validation:** Pydantic models enforce strict bounds on input data (e.g., Study Hours `0-24`, Attendance `0-100`).
*   **Output Clamping:** The ML model uses Linear Regression. To prevent mathematically valid but logically impossible predictions (e.g., a grade of 102%), the API clamps outputs between 0 and 100.
*   **Automated Testing:** Comprehensive test suite using **Pytest** with isolated temporary SQLite databases, achieving blazing-fast test execution.

## 🛠️ Tech Stack
*   **Framework:** FastAPI (Python 3.11+)
*   **Database:** PostgreSQL (Production) / SQLite (Local/Testing)
*   **ORM:** SQLAlchemy
*   **Machine Learning:** Scikit-Learn, Joblib, NumPy
*   **Security:** Argon2 (Passwords), SHA-256 (API Keys)
*   **Testing:** Pytest, HTTPX
*   **Deployment:** Docker, Render, GitHub Actions (CI)

## 🏗️ Architecture & Folder Structure
The project follows a modular architecture to ensure separation of concerns and prevent circular imports.

```text
secure_prediction_api/
│
├── app/
│   ├── __init__.py
│   ├── main.py            # FastAPI app setup, routes, and dependencies
│   ├── config.py          # Environment variables (Pydantic Settings)
│   ├── database.py        # SQLAlchemy engine and models
│   ├── auth.py            # Argon2 hashing, API Key generation, SHA-256
│   └── ml_model.py        # Loading and running the ML model
│
├── static/
│   └── index.html         # Simple frontend UI to test the model
│
├── tests/
│   ├── __init__.py
│   ├── conftest.py        # Pytest fixtures (isolated DB setup)
│   └── test_app.py        # Comprehensive test suite
│
├── .env.example           # Example environment variables
├── Dockerfile             # Container definition for the API
├── docker-compose.yml     # Orchestrates API, PostgreSQL, and Redis
├── requirements.txt       # Python dependencies
└── init_db.py             # Script to initialize database tables
💻 Local Development Setup
1. Clone the repository
git clone https://github.com/YOUR_USERNAME/secure_prediction_api.git
cd secure_prediction_api
2. Set up the Virtual Environment
python -m venv venv

# Windows
.\venv\Scripts\activate
# macOS/Linux
source venv/bin/activate
3. Install dependencies
pip install -r requirements.txt
4. Initialize the Database

Create a test user and generate an API key locally:
python init_db.py
5. Run the API
uvicorn app.main:app --reload
Frontend UI: http://127.0.0.1:8000/
Swagger Docs: http://127.0.0.1:8000/docs

🧪 Running Tests
To run the isolated test suite:
pytest -q
🐳 Running with Docker (Production Mode)
This project includes a docker-compose.yml that spins up the API, a PostgreSQL database, and a Redis instance.
docker-compose up --build
The API will be available at http://localhost:8000.

🔒 API Endpoints
Method	Endpoint	Description	Auth Required
POST	/signup	Create a new user. Returns an API Key (shown once).	No
POST	/predict	Submit features to get an ML prediction.	Yes (X-API-Key)
GET	/history	View your past predictions.	Yes (X-API-Key)
GET	/	Serves the Frontend UI.	No
