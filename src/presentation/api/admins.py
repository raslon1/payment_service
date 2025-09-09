from fastapi import APIRouter, Depends, HTTPException, status
from typing import List
from dishka.integrations.fastapi import FromDishka, inject

from src.application.services.user_service import AdminService
from src.application.mappers.user_mapper import UserMapper, AccountMapper
from src.presentation.schemas.user import (
    UserResponse,
    UserCreate,
    UserUpdate,
    AccountResponse,
)
from src.infrastructure.security import get_current_admin_user

router = APIRouter()


@router.get("/me", response_model=UserResponse)
@inject
async def read_admins_me(current_user=Depends(get_current_admin_user)):
    return UserMapper.to_dto(current_user)


@router.get("/users", response_model=List[UserResponse])
@inject
async def read_users(
    skip: int = 0,
    limit: int = 100,
    admin_service: FromDishka[AdminService] = Depends(),
    current_user=Depends(get_current_admin_user),
):
    users = await admin_service.get_all_users(skip, limit)
    return [UserMapper.to_dto(user) for user in users]


@router.post("/users", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
@inject
async def create_user(
    user: UserCreate,
    admin_service: FromDishka[AdminService] = Depends(),
    current_user=Depends(get_current_admin_user),
):
    try:
        db_user = await admin_service.create_user(
            email=user.email, full_name=user.full_name, password=user.password
        )
        return UserMapper.to_dto(db_user)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.put("/users/{user_id}", response_model=UserResponse)
@inject
async def update_user(
    user_id: int,
    user_update: UserUpdate,
    admin_service: FromDishka[AdminService] = Depends(),
    current_user=Depends(get_current_admin_user),
):
    try:
        db_user = await admin_service.update_user(
            user_id=user_id,
            email=user_update.email,
            full_name=user_update.full_name,
            password=user_update.password,
        )
        return UserMapper.to_dto(db_user)
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))


@router.delete("/users/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
@inject
async def delete_user(
    user_id: int,
    admin_service: FromDishka[AdminService] = Depends(),
    current_user=Depends(get_current_admin_user),
):
    result = await admin_service.delete_user(user_id)
    if not result:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="User not found"
        )
    return


@router.get("/users/{user_id}/accounts", response_model=List[AccountResponse])
@inject
async def read_user_accounts(
    user_id: int,
    admin_service: FromDishka[AdminService] = Depends(),
    current_user=Depends(get_current_admin_user),
):
    try:
        accounts = await admin_service.get_user_accounts(user_id)
        return [AccountMapper.to_dto(account) for account in accounts]
    except Exception as e:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(e))
