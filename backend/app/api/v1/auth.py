from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.dependencies.auth import get_current_user
from app.dependencies.database import get_db
from app.models.user import User
from app.schemas import TokenResponse, UserCreate, UserLogin, UserResponse
from app.services.auth_service import AccountStatusError, AuthService, ForbiddenRoleError
from app.utils.rate_limit import enforce_auth_rate_limit

router = APIRouter(
    prefix="/auth",
    tags=["auth"],
)

auth_service = AuthService()


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=201,
    dependencies=[Depends(enforce_auth_rate_limit)],
)
def register_user(userdata: UserCreate, db: Session = Depends(get_db)):
    try:
        return auth_service.register_user(db, userdata)
    except ForbiddenRoleError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc))


@router.post(
    "/login",
    response_model=TokenResponse,
    dependencies=[Depends(enforce_auth_rate_limit)],
)
def login(userdata: UserLogin, db: Session = Depends(get_db)):
    try:
        token = auth_service.login(db, userdata.email, userdata.password)
        return {"access_token": token, "token_type": "bearer"}
    except AccountStatusError as exc:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc))


@router.get("/me", response_model=UserResponse)
def get_me(current_user: User = Depends(get_current_user)):
    return current_user
