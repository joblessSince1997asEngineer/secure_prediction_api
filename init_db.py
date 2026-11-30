from app.database import SessionLocal, User, Base, engine
from app.auth import hash_password, generate_api_key, hash_api_key

def init_db():
    # Create tables if they don't exist
    Base.metadata.create_all(bind=engine)
    print("Database tables created ✅")

    db = SessionLocal()
    
    # Check if a test user already exists
    if not db.query(User).filter(User.username == "testuser").first():
        raw_api_key = generate_api_key()
        test_user = User(
            username="testuser",
            hashed_password=hash_password("testpass123"),
            api_key_hash=hash_api_key(raw_api_key)
        )
        db.add(test_user)
        db.commit()
        print(f"Test user created ✅")
        print(f"API Key: {raw_api_key} (Save this, it won't be shown again!)")
    else:
        print("Test user already exists, skipping creation.")
        
    db.close()

if __name__ == "__main__":
    init_db()