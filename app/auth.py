import secrets
import hashlib
from sqlalchemy.orm import Session
from app.database import User
from argon2 import PasswordHasher
from argon2.exceptions import VerifyMismatchError, InvalidHashError

ph = PasswordHasher()

def hash_password(password: str) -> str:
    return ph.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    try:
        return ph.verify(hashed_password, plain_password)
    except (VerifyMismatchError, InvalidHashError):
        return False

def generate_api_key() -> str:
    # Generate a key like: sk_live_9a8b7c6d5e4f...
    return f"sk_live_{secrets.token_urlsafe(32)}"

def hash_api_key(raw_key: str) -> str:
    # Hash the key so we don't store plaintext in the DB
    return hashlib.sha256(raw_key.encode()).hexdigest()

def get_user_by_api_key(db: Session, api_key: str):
    # Hash the incoming key and look for the hash in the DB
    hashed = hash_api_key(api_key)
    return db.query(User).filter(User.api_key_hash == hashed).first()