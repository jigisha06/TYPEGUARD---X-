"""Password helpers for TYPEGUARD X backend.
For demo deployment this uses SHA-256 to match the old project.
For production, upgrade to bcrypt/argon2.
"""
import hashlib


def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def verify_password(password: str, stored_hash: str) -> bool:
    return hash_password(password) == stored_hash
