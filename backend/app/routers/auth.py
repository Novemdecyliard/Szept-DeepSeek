
from fastapi import APIRouter, Depends, HTTPException, Response, status
from fastapi import Request
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.database.dependencies import get_db
from app.models import User
from app.schemas import LoginRequest, RegisterRequest, UserResponse
from app.services.security import hash_password, verify_password
from app.services.sessions import (
    create_session,
    delete_session,
    get_session,
)

router = APIRouter(prefix="/api/auth", tags=["authentication"])

COOKIE_NAME = "szept_session"


def get_current_user(
    request: Request,
    db: Session = Depends(get_db),
) -> User:
    token = request.cookies.get(COOKIE_NAME)

    if not token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Nie jesteś zalogowany.",
        )

    session = get_session(db, token)

    if session is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Sesja wygasła lub jest nieprawidłowa.",
        )

    user = db.get(User, session.user_id)

    if user is None or not user.is_active:
        delete_session(db, token)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Konto jest niedostępne.",
        )

    return user


def require_admin(
    current_user: User = Depends(get_current_user),
) -> User:
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Nie masz uprawnień administratora.",
        )

    return current_user


def set_session_cookie(response: Response, token: str) -> None:
    response.set_cookie(
        key=COOKIE_NAME,
        value=token,
        max_age=settings.session_expire_hours * 3600,
        httponly=True,
        secure=settings.app_env == "production",
        samesite="lax",
        path="/",
    )


@router.post("/register", response_model=UserResponse, status_code=201)
def register(
    data: RegisterRequest,
    response: Response,
    db: Session = Depends(get_db),
):
    if not data.passwords_match():
        raise HTTPException(
            status_code=400,
            detail="Hasła nie są identyczne.",
        )

    if db.scalar(select(User.id).where(User.email == data.email)):
        raise HTTPException(
            status_code=409,
            detail="Ten adres e-mail jest już zajęty.",
        )

    if db.scalar(select(User.id).where(User.nickname == data.nickname)):
        raise HTTPException(
            status_code=409,
            detail="Ten nickname jest już zajęty.",
        )

    user = User(
        email=data.email,
        nickname=data.nickname,
        display_name=data.nickname.capitalize(),
        password_hash=hash_password(data.password),
    )

    db.add(user)

    try:
        db.commit()
        db.refresh(user)
    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Adres e-mail lub nickname jest już zajęty.",
        )

    token, _ = create_session(db, user.id)
    set_session_cookie(response, token)

    return user


@router.post("/login", response_model=UserResponse)
def login(
    data: LoginRequest,
    response: Response,
    db: Session = Depends(get_db),
):
    identifier = data.identifier.strip().lower()

    if identifier.startswith("@"):
        identifier = identifier[1:]

    user = db.scalar(
        select(User).where(
            or_(
                User.email == identifier,
                User.nickname == identifier,
            )
        )
    )

    if user is None or not verify_password(
        data.password,
        user.password_hash,
    ):
        raise HTTPException(
            status_code=401,
            detail="Nieprawidłowy login lub hasło.",
        )

    if not user.is_active:
        raise HTTPException(
            status_code=403,
            detail="Konto jest nieaktywne.",
        )

    token, _ = create_session(db, user.id)
    set_session_cookie(response, token)

    return user


@router.post("/logout", status_code=204)
def logout(
    request: Request,
    response: Response,
    db: Session = Depends(get_db),
):
    token = request.cookies.get(COOKIE_NAME)

    if token:
        delete_session(db, token)

    response.delete_cookie(
        key=COOKIE_NAME,
        path="/",
        httponly=True,
        secure=settings.app_env == "production",
        samesite="lax",
    )

    response.status_code = 204
    return response


@router.get("/me", response_model=UserResponse)
def get_me(
    current_user: User = Depends(get_current_user),
):
    return current_user
