from datetime import timedelta
from fastapi import APIRouter, Depends, HTTPException, status, Form
from dishka.integrations.fastapi import FromDishka, inject

from src.application.services.user_service import UserService
from src.presentation.schemas.user import Token
from src.infrastructure.security import create_access_token, ACCESS_TOKEN_EXPIRE_MINUTES

router = APIRouter()


@router.post("/token", response_model=Token)
@inject
async def login_for_access_token(
    username: str = Form(...),
    password: str = Form(...),
    user_service: FromDishka[UserService] = Depends(),
):
    user = await user_service.authenticate_user(username, password)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect email or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(user.id), "is_admin": user.is_admin},
        expires_delta=access_token_expires,
    )

    return {"access_token": access_token, "token_type": "bearer"}
