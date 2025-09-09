from sqlalchemy.ext.asyncio import AsyncSession
from src.domain.unit_of_work import UnitOfWork
from src.infrastructure.repositories.user_repository import (
    SqlUserRepository,
    SqlAccountRepository,
    SqlPaymentRepository,
)


class SqlAlchemyUnitOfWork(UnitOfWork):
    def __init__(self, session_factory):
        self.session_factory = session_factory
        self._session: AsyncSession = None

    async def __aenter__(self):
        self._session = self.session_factory()
        self.users = SqlUserRepository(self._session)
        self.accounts = SqlAccountRepository(self._session)
        self.payments = SqlPaymentRepository(self._session)
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            await self.rollback()
        else:
            await self.commit()
        await self._session.close()

    async def commit(self):
        await self._session.commit()

    async def rollback(self):
        await self._session.rollback()

    @property
    def users(self) -> SqlUserRepository:
        return self._users

    @users.setter
    def users(self, value: SqlUserRepository):
        self._users = value

    @property
    def accounts(self) -> SqlAccountRepository:
        return self._accounts

    @accounts.setter
    def accounts(self, value: SqlAccountRepository):
        self._accounts = value

    @property
    def payments(self) -> SqlPaymentRepository:
        return self._payments

    @payments.setter
    def payments(self, value: SqlPaymentRepository):
        self._payments = value
