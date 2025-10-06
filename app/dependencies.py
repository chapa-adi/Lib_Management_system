from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from jose import jwt, JWTError
from app.auth import SECRET_KEY, ALGORITHM
from app.models import UserRole

# Simple bearer scheme (no username/password form in Swagger)
security = HTTPBearer()

# ✅ Decode and verify token
def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    token = credentials.credentials
    try:
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        role: str = payload.get("role")

        if email is None or role is None:
            raise HTTPException(status_code=401, detail="Invalid token")

        return {"email": email, "role": role}
    except JWTError:
        raise HTTPException(status_code=401, detail="Invalid or expired token")


# ✅ Role-based access control helpers
def require_admin(current_user: dict = Depends(get_current_user)):
    if current_user["role"] != UserRole.admin:
        raise HTTPException(status_code=403, detail="Admins only")
    return current_user


def require_librarian(current_user: dict = Depends(get_current_user)):
    if current_user["role"] not in [UserRole.admin, UserRole.librarian]:
        raise HTTPException(status_code=403, detail="Librarian or Admin only")
    return current_user


def require_member(current_user: dict = Depends(get_current_user)):
    if current_user["role"] != UserRole.member:
        raise HTTPException(status_code=403, detail="Members only")
    return current_user
