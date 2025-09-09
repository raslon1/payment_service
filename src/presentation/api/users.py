from fastapi import APIRouter, Depends
from typing import List
from dishka.integrations.fastapi import FromDishka, inject

from src.application.services.user_service import UserService
from src.application.mappers.user_mapper import UserMapper, AccountMapper, PaymentMapper
from src.presentation.schemas.user import UserResponse, AccountResponse, PaymentResponse
from src.infrastructure.security import get_current_active_user

router = APIRouter()


@router.get("/me", response_model=UserResponse)
@inject
async def read_users_me(
    user_service: FromDishka[UserService] = Depends(),
    current_user=Depends(get_current_active_user),
):
    return UserMapper.to_dto(current_user)


@router.get("/accounts", response_model=List[AccountResponse])
@inject
async def read_user_accounts(
    user_service: FromDishka[UserService] = Depends(),
    current_user=Depends(get_current_active_user),
):
    accounts = await user_service.get_user_accounts(current_user.id)
    return [AccountMapper.to_dto(account) for account in accounts]


@router.get("/payments", response_model=List[PaymentResponse])
@inject
async def read_user_payments(
    user_service: FromDishka[UserService] = Depends(),
    current_user=Depends(get_current_active_user),
):
    payments = await user_service.get_user_payments(current_user.id)
    return [PaymentMapper.to_dto(payment) for payment in payments]
