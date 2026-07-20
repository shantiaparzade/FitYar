
from __future__ import annotations

import bcrypt


def hash_password(plain_password: str) -> str:
    if not plain_password:
        raise ValueError("Password cannot be empty.")
    salt = bcrypt.gensalt(rounds=12)
    hashed = bcrypt.hashpw(plain_password.encode("utf-8"), salt)
    return hashed.decode("utf-8")


def verify_password(plain_password: str, stored_hash: str) -> bool:
    if not plain_password or not stored_hash:
        return False
    try:
        return bcrypt.checkpw(plain_password.encode("utf-8"),
                               stored_hash.encode("utf-8"))
    except (ValueError, TypeError):
        return False
