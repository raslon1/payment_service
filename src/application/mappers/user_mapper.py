from src.domain.models.user import User, Account, Payment
from src.application.dtos.user_dto import UserDTO, AccountDTO, PaymentDTO


class UserMapper:
    @staticmethod
    def to_dto(user: User) -> UserDTO:
        return UserDTO(
            id=user.id,
            email=user.email,
            full_name=user.full_name,
            is_admin=user.is_admin,
            created_at=user.created_at,
        )


class AccountMapper:
    @staticmethod
    def to_dto(account: Account) -> AccountDTO:
        return AccountDTO(
            id=account.id,
            user_id=account.user_id,
            balance=account.balance,
            created_at=account.created_at,
        )


class PaymentMapper:
    @staticmethod
    def to_dto(payment: Payment) -> PaymentDTO:
        return PaymentDTO(
            id=payment.id,
            transaction_id=payment.transaction_id,
            user_id=payment.user_id,
            account_id=payment.account_id,
            amount=payment.amount,
            created_at=payment.created_at,
        )
