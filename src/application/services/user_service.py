from typing import List, Optional
from src.domain.models.user import User, Account, Payment
from src.domain.unit_of_work import UnitOfWork
from src.domain.exceptions import UserNotFoundException


class UserService:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    async def authenticate_user(self, email: str, password: str) -> Optional[User]:
        async with self.uow:
            user = await self.uow.users.get_by_email(email)
            if user and user.verify_password(password):
                return user
            return None

    async def get_user_by_id(self, user_id: int) -> User:
        async with self.uow:
            user = await self.uow.users.get_by_id(user_id)
            if not user:
                raise UserNotFoundException(f"User with id {user_id} not found")
            return user

    async def get_current_user(self, user_id: int) -> User:
        return await self.get_user_by_id(user_id)

    async def get_user_accounts(self, user_id: int) -> List[Account]:
        async with self.uow:
            accounts = await self.uow.accounts.get_by_user_id(user_id)
            return accounts

    async def get_user_payments(self, user_id: int) -> List[Payment]:
        async with self.uow:
            payments = await self.uow.payments.get_by_user_id(user_id)
            return payments


class AdminService:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow

    async def get_all_users(self, skip: int = 0, limit: int = 100) -> List[User]:
        async with self.uow:
            users = await self.uow.users.get_all(skip, limit)
            return users

    async def create_user(
        self, email: str, full_name: str, password: str, is_admin: bool = False
    ) -> User:
        async with self.uow:
            # Check if user already exists
            existing_user = await self.uow.users.get_by_email(email)
            if existing_user:
                raise ValueError("User with this email already exists")

            # Create new user
            user = User(
                id=None,
                email=email,
                full_name=full_name,
                hashed_password="",  # Will be set by set_password
                is_admin=is_admin,
            )
            user.set_password(password)

            # Save user
            user = await self.uow.users.create(user)
            return user

    async def update_user(
        self,
        user_id: int,
        email: str = None,
        full_name: str = None,
        password: str = None,
    ) -> User:
        async with self.uow:
            user = await self.uow.users.get_by_id(user_id)
            if not user:
                raise UserNotFoundException(f"User with id {user_id} not found")

            if email is not None:
                user.email = email
            if full_name is not None:
                user.full_name = full_name
            if password is not None:
                user.set_password(password)

            user = await self.uow.users.update(user)
            return user

    async def delete_user(self, user_id: int) -> bool:
        async with self.uow:
            result = await self.uow.users.delete(user_id)
            return result

    async def get_user_accounts(self, user_id: int) -> List[Account]:
        async with self.uow:
            # Verify user exists
            user = await self.uow.users.get_by_id(user_id)
            if not user:
                raise UserNotFoundException(f"User with id {user_id} not found")

            accounts = await self.uow.accounts.get_by_user_id(user_id)
            return accounts
