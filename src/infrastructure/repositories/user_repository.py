from typing import List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from src.domain.models.user import User, Account, Payment
from src.domain.repositories.user_repository import (
    UserRepository,
    AccountRepository,
    PaymentRepository,
)
from src.infrastructure.database.models import UserOrm, AccountOrm, PaymentOrm


class SqlUserRepository(UserRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, user: User) -> User:
        user_orm = UserOrm(
            email=user.email,
            full_name=user.full_name,
            hashed_password=user.hashed_password,
            is_admin=user.is_admin,
        )
        self.session.add(user_orm)
        await self.session.flush()

        # Update the domain model with the generated ID
        user.id = user_orm.id
        user.created_at = user_orm.created_at
        user.updated_at = user_orm.updated_at
        return user

    async def get_by_id(self, user_id: int) -> Optional[User]:
        result = await self.session.execute(
            select(UserOrm).where(UserOrm.id == user_id)
        )
        user_orm = result.scalar_one_or_none()
        if user_orm:
            return User(
                id=user_orm.id,
                email=user_orm.email,
                full_name=user_orm.full_name,
                hashed_password=user_orm.hashed_password,
                is_admin=user_orm.is_admin,
                created_at=user_orm.created_at,
                updated_at=user_orm.updated_at,
            )
        return None

    async def get_by_email(self, email: str) -> Optional[User]:
        result = await self.session.execute(
            select(UserOrm).where(UserOrm.email == email)
        )
        user_orm = result.scalar_one_or_none()
        if user_orm:
            return User(
                id=user_orm.id,
                email=user_orm.email,
                full_name=user_orm.full_name,
                hashed_password=user_orm.hashed_password,
                is_admin=user_orm.is_admin,
                created_at=user_orm.created_at,
                updated_at=user_orm.updated_at,
            )
        return None

    async def get_all(self, skip: int = 0, limit: int = 100) -> List[User]:
        result = await self.session.execute(select(UserOrm).offset(skip).limit(limit))
        users_orm = result.scalars().all()
        return [
            User(
                id=user_orm.id,
                email=user_orm.email,
                full_name=user_orm.full_name,
                hashed_password=user_orm.hashed_password,
                is_admin=user_orm.is_admin,
                created_at=user_orm.created_at,
                updated_at=user_orm.updated_at,
            )
            for user_orm in users_orm
        ]

    async def update(self, user: User) -> User:
        result = await self.session.execute(
            select(UserOrm).where(UserOrm.id == user.id)
        )
        user_orm = result.scalar_one_or_none()
        if user_orm:
            user_orm.email = user.email
            user_orm.full_name = user.full_name
            user_orm.hashed_password = user.hashed_password
            user_orm.is_admin = user.is_admin
            user_orm.updated_at = user.updated_at
            await self.session.flush()
            user.updated_at = user_orm.updated_at
            return user
        raise ValueError(f"User with id {user.id} not found")

    async def delete(self, user_id: int) -> bool:
        result = await self.session.execute(
            select(UserOrm).where(UserOrm.id == user_id)
        )
        user_orm = result.scalar_one_or_none()
        if user_orm:
            await self.session.delete(user_orm)
            return True
        return False


class SqlAccountRepository(AccountRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, account: Account) -> Account:
        account_orm = AccountOrm(user_id=account.user_id, balance=account.balance)
        self.session.add(account_orm)
        await self.session.flush()

        account.id = account_orm.id
        account.created_at = account_orm.created_at
        account.updated_at = account_orm.updated_at
        return account

    async def get_by_id(self, account_id: int) -> Optional[Account]:
        result = await self.session.execute(
            select(AccountOrm).where(AccountOrm.id == account_id)
        )
        account_orm = result.scalar_one_or_none()
        if account_orm:
            return Account(
                id=account_orm.id,
                user_id=account_orm.user_id,
                balance=account_orm.balance,
                created_at=account_orm.created_at,
                updated_at=account_orm.updated_at,
            )
        return None

    async def get_by_user_id(self, user_id: int) -> List[Account]:
        result = await self.session.execute(
            select(AccountOrm).where(AccountOrm.user_id == user_id)
        )
        accounts_orm = result.scalars().all()
        return [
            Account(
                id=account_orm.id,
                user_id=account_orm.user_id,
                balance=account_orm.balance,
                created_at=account_orm.created_at,
                updated_at=account_orm.updated_at,
            )
            for account_orm in accounts_orm
        ]

    async def update(self, account: Account) -> Account:
        result = await self.session.execute(
            select(AccountOrm).where(AccountOrm.id == account.id)
        )
        account_orm = result.scalar_one_or_none()
        if account_orm:
            account_orm.balance = account.balance
            account_orm.updated_at = account.updated_at
            await self.session.flush()
            account.updated_at = account_orm.updated_at
            return account
        raise ValueError(f"Account with id {account.id} not found")


class SqlPaymentRepository(PaymentRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def create(self, payment: Payment) -> Payment:
        payment_orm = PaymentOrm(
            transaction_id=payment.transaction_id,
            user_id=payment.user_id,
            account_id=payment.account_id,
            amount=payment.amount,
        )
        self.session.add(payment_orm)
        await self.session.flush()

        payment.id = payment_orm.id
        payment.created_at = payment_orm.created_at
        return payment

    async def get_by_id(self, payment_id: int) -> Optional[Payment]:
        result = await self.session.execute(
            select(PaymentOrm).where(PaymentOrm.id == payment_id)
        )
        payment_orm = result.scalar_one_or_none()
        if payment_orm:
            return Payment(
                id=payment_orm.id,
                transaction_id=payment_orm.transaction_id,
                user_id=payment_orm.user_id,
                account_id=payment_orm.account_id,
                amount=payment_orm.amount,
                created_at=payment_orm.created_at,
            )
        return None

    async def get_by_transaction_id(self, transaction_id: str) -> Optional[Payment]:
        result = await self.session.execute(
            select(PaymentOrm).where(PaymentOrm.transaction_id == transaction_id)
        )
        payment_orm = result.scalar_one_or_none()
        if payment_orm:
            return Payment(
                id=payment_orm.id,
                transaction_id=payment_orm.transaction_id,
                user_id=payment_orm.user_id,
                account_id=payment_orm.account_id,
                amount=payment_orm.amount,
                created_at=payment_orm.created_at,
            )
        return None

    async def get_by_user_id(self, user_id: int) -> List[Payment]:
        result = await self.session.execute(
            select(PaymentOrm).where(PaymentOrm.user_id == user_id)
        )
        payments_orm = result.scalars().all()
        return [
            Payment(
                id=payment_orm.id,
                transaction_id=payment_orm.transaction_id,
                user_id=payment_orm.user_id,
                account_id=payment_orm.account_id,
                amount=payment_orm.amount,
                created_at=payment_orm.created_at,
            )
            for payment_orm in payments_orm
        ]

    async def update(self, payment: Payment) -> Payment:
        result = await self.session.execute(
            select(PaymentOrm).where(PaymentOrm.id == payment.id)
        )
        payment_orm = result.scalar_one_or_none()
        if payment_orm:
            payment_orm.amount = payment.amount
            await self.session.flush()
            return payment
        raise ValueError(f"Payment with id {payment.id} not found")
