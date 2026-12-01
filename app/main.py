from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from fastapi import FastAPI, Depends, HTTPException
from fastapi.security import APIKeyHeader
from pydantic import BaseModel, Field
from app.ml_model import model
import json
import time
from sqlalchemy.orm import Session

from app.database import SessionLocal, User, Prediction
from app.auth import get_user_by_api_key, hash_password, generate_api_key, hash_api_key

# ---------- APP SETUP ----------
app = FastAPI(title="Secure Prediction API")
from app.database import Base, engine

# Create database tables on startup
Base.metadata.create_all(bind=engine)
# Serve the static folder
app.mount("/static", StaticFiles(directory="static"), name="static")

# Replace the old root route with this one:
@app.get("/")
def read_root():
    return FileResponse('static/index.html')



# ---------- DATABASE DEPENDENCY ----------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# ---------- INPUT SCHEMA ----------
class SignupInput(BaseModel):
    username: str = Field(min_length=3, max_length=64)
    password: str = Field(min_length=8, max_length=128)

class PredictionInput(BaseModel):
    study_hours: float = Field(ge=0, le=24)
    attendance: float = Field(ge=0, le=100)
    prev_grade: float = Field(ge=0, le=100)

# ---------- API KEY HEADER ----------
api_key_header = APIKeyHeader(name="X-API-Key")

# ---------- SIMPLE IN-MEMORY RATE LIMITER ----------
request_tracker = {}
RATE_LIMIT_SECONDS = 6

# ---------- ENDPOINT 1: SIGNUP (Public) ----------
@app.post("/signup")
def signup(user_data: SignupInput, db: Session = Depends(get_db)):
    existing_user = db.query(User).filter(User.username == user_data.username).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="Username already exists")
    
    raw_api_key = generate_api_key()
    
    new_user = User(
        username=user_data.username,
        hashed_password=hash_password(user_data.password),
        api_key_hash=hash_api_key(raw_api_key)
    )
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    
    return {
        "username": new_user.username,
        "api_key": raw_api_key, 
        "message": "User created successfully. Keep your API key secure."
    }

# ---------- ENDPOINT 2: PREDICT (Requires API Key, Rate Limited) ----------
@app.post("/predict")
def predict(
    input_data: PredictionInput,
    api_key: str = Depends(api_key_header),
    db: Session = Depends(get_db)
):
    # 1. Authenticate FIRST (Prevents attackers from filling memory with fake keys)
    user = get_user_by_api_key(db, api_key)
    if not user:
        raise HTTPException(status_code=403, detail="Invalid API Key")

    # 2. Rate limit by user.id (Safe, because IDs are bounded by the database)
    current_time = time.time()
    
    # Clean up old entries periodically to prevent memory leaks
    if len(request_tracker) > 1000:
        for uid, last_time in list(request_tracker.items()):
            if current_time - last_time > RATE_LIMIT_SECONDS:
                del request_tracker[uid]

    if user.id in request_tracker:
        time_since_last = current_time - request_tracker[user.id]
        if time_since_last < RATE_LIMIT_SECONDS:
            wait_time = int(RATE_LIMIT_SECONDS - time_since_last) + 1
            # Standard HTTP header telling the client to wait
            raise HTTPException(
                status_code=429, 
                detail="Too Many Requests",
                headers={"Retry-After": str(wait_time)}
            )
            
    request_tracker[user.id] = current_time

    # 3. Run prediction
    features = [[input_data.study_hours, input_data.attendance, input_data.prev_grade]]
    prediction = model.predict(features)[0]
# Clamp the prediction between 0 and 100
    prediction = max(0.0, min(100.0, float(prediction)))
    
    # Save to database
    new_pred = Prediction(
        user_id=user.id,
        input_data=json.dumps(input_data.model_dump()),
        predicted_score=float(prediction)
    )
    db.add(new_pred)
    db.commit()
    
    return {"prediction": float(prediction)}

# ---------- ENDPOINT 3: HISTORY (Requires API Key) ----------
@app.get("/history")
def get_history(
    api_key: str = Depends(api_key_header),
    db: Session = Depends(get_db),
):
    user = get_user_by_api_key(db, api_key)
    if not user:
        raise HTTPException(status_code=403, detail="Invalid API Key")
    predictions = db.query(Prediction).filter(Prediction.user_id == user.id).all()
    return [
        {
            "input_data": json.loads(p.input_data),
            "predicted_score": p.predicted_score,
            "timestamp": p.timestamp,
        }
        for p in predictions
    ]

# ---------- ENDPOINT 4: ROOT ----------
@app.get("/")
def read_root():
    return FileResponse('static/index.html')