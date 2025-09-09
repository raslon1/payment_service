import hashlib
from src.domain.models.user import Payment, Account
from src.domain.unit_of_work import UnitOfWork
from src.domain.exceptions import UserNotFoundException, InvalidSignatureException
from src.infrastructure.settings import settings
from src.presentation.schemas.payments import PaymentDto


class PaymentService:
    def __init__(self, uow: UnitOfWork):
        self.uow = uow
        self.secret_key = settings.PAYMENT_SECRET_KEY

    def verify_signature(self, data: dict, signature: str) -> bool:
        sorted_keys = sorted(data.keys())

        hash_string = ""
        for key in sorted_keys:
            if key != "signature":
                hash_string += str(data[key])

        hash_string += self.secret_key

        generated_signature = hashlib.sha256(hash_string.encode()).hexdigest()

        return generated_signature == signature

    async def process_webhook_payment(self, payment_data: PaymentDto) -> dict:
        transaction_id = payment_data.transaction_id
        user_id = payment_data.user_id
        account_id = payment_data.account_id
        amount = payment_data.amount
        signature = payment_data.signature

        if not all([transaction_id, user_id, account_id, amount, signature]):
            raise ValueError("Missing required fields")

        if not self.verify_signature(payment_data.model_dump(), signature):
            raise InvalidSignatureException("Invalid signature")

        async with self.uow:
            existing_payment = await self.uow.payments.get_by_transaction_id(
                transaction_id
            )
            if existing_payment:
                raise ValueError("Transaction already processed")

            user = await self.uow.users.get_by_id(user_id)
            if not user:
                raise UserNotFoundException("User not found")

            account = await self.uow.accounts.get_by_id(account_id)
            if not account:
                account = Account(id=None, user_id=user_id, balance=0)
                account = await self.uow.accounts.create(account)

            payment = Payment(
                id=None,
                transaction_id=transaction_id,
                user_id=user_id,
                account_id=account_id,
                amount=amount,
            )
            await self.uow.payments.create(payment)

            account.balance += amount
            await self.uow.accounts.update(account)

            return {"message": "Payment processed successfully"}
