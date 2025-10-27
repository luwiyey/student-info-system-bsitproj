import jwt, datetime, os
from passlib.hash import pbkdf2_sha256 as sha256

def generate_token(payload, secret, exp_seconds=3600):
    data = payload.copy()
    data["exp"] = datetime.datetime.utcnow() + datetime.timedelta(seconds=exp_seconds)
    return jwt.encode(data, secret, algorithm="HS256")

def decode_token(token, secret):
    try:
        return jwt.decode(token, secret, algorithms=["HS256"])
    except Exception:
        return None
