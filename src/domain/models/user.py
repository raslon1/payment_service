from dataclasses import dataclass
from datetime import datetime
from typing import Optional


@dataclass
class User:
    id: Optional[int]
    email: str
    full_name: str
    hashed_password: str
    is_admin: bool = False
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    def verify_password(self, plain_password: str) -> bool:
        from passlib.context import CryptContext

        pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
        return pwd_context.verify(plain_password, self.hashed_password)

    def set_password(self, password: str) -> None:
        from passlib.context import CryptContext

        pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
        self.hashed_password = pwd_context.hash(password)


@dataclass
class Account:
    id: Optional[int]
    user_id: int
    balance: int = 0
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None


@dataclass
class Payment:
    id: Optional[int]
    transaction_id: str
    user_id: int
    account_id: int
    amount: int
    created_at: Optional[datetime] = None
