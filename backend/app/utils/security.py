from datetime import datetime, timedelta

from jose import jwt
from passlib.context import CryptContext

# JWT CONFIGURATION
# In a production environment, SECRET_KEY should come from an environment variable.
SECRET_KEY = "supersecretkey"
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24

# PASSWORD HASHING CONFIGURATION
# bcrypt is used to store passwords securely instead of saving plain text.
pwd_context = CryptContext(
    schemes=["bcrypt"],
    deprecated="auto"
)


def hash_password(password: str):
    """
    Hash a plain text password using bcrypt.

    bcrypt has a 72-byte input limit, so the password is checked before
    hashing to avoid runtime errors with long passwords.
    """

    # BCRYPT LENGTH CHECK
    password_bytes = password.encode("utf-8")

    if len(password_bytes) > 72:
        raise ValueError(
            "Password too long for bcrypt"
        )

    return pwd_context.hash(password)


def verify_password(password: str, hashed: str):
    """
    Compare a plain text password with a previously hashed password.
    """

    return pwd_context.verify(password, hashed)


def create_access_token(data: dict):
    """
    Create a JWT access token with an expiration date.

    The user id is stored in the "sub" claim by the authentication route.
    """

    # COPY TOKEN PAYLOAD
    # Copying avoids mutating the original dictionary passed by the caller.
    to_encode = data.copy()

    # TOKEN EXPIRATION
    expire = datetime.utcnow() + timedelta(
        minutes=ACCESS_TOKEN_EXPIRE_MINUTES
    )

    to_encode.update({"exp": expire})

    return jwt.encode(
        to_encode,
        SECRET_KEY,
        algorithm=ALGORITHM
    )