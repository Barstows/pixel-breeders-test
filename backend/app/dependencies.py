from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.utils.security import SECRET_KEY, ALGORITHM

# AUTHENTICATION SCHEME 
# HTTPBearer reads the "Authorization: Bearer <token>" header from requests.
security = HTTPBearer()


def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
):
    """
    Decode the JWT token sent in the Authorization header and return
    the authenticated user.

    This dependency is used by protected routes to guarantee that file
    operations are always tied to the logged-in user.
    """

    # EXTRACT TOKEN
    # HTTPBearer already removes the "Bearer" prefix and exposes only the token.
    token = credentials.credentials

    try:
        # DECODE JWT 
        # The user id is stored in the "sub" claim when the token is created.
        payload = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=[ALGORITHM]
        )

        user_id = int(payload.get("sub"))

    except (JWTError, ValueError, TypeError):
        raise HTTPException(
            status_code=401,
            detail="Invalid token"
        )

    # LOAD AUTHENTICATED USER
    # Fetching the user from the database ensures the account still exists.
    user = db.query(User).filter(
        User.id == user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=401,
            detail="User not found"
        )

    return user