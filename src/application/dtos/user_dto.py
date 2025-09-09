from dataclasses import dataclass
from datetime import datetime


@dataclass
class UserDTO:
    id: int
    email: str
    full_name: str
    is_admin: bool
    created_at: datetime


@dataclass
class AccountDTO:
    id: int
    user_id: int
    balance: int
    created_at: datetime


@dataclass
class PaymentDTO:
    id: int
    transaction_id: str
    user_id: int
    account_id: int
    amount: int
    created_at: datetime


@dataclass
class TokenDTO:
    access_token: str
    token_type: str
