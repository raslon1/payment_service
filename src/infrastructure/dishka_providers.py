from dishka import Provider, Scope, provide
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, AsyncEngine, async_sessionmaker
from src.domain.unit_of_work import UnitOfWork
from src.infrastructure.database.unit_of_work import SqlAlchemyUnitOfWork
from src.application.services.user_service import UserService, AdminService
from src.application.services.payment_service import PaymentService
from src.infrastructure.settings import settings


class DatabaseProvider(Provider):
    @provide(scope=Scope.APP)
    def get_database_url(self) -> str:
        return settings.database_url()

    @provide(scope=Scope.APP)
    def get_engine(self, database_url: str) -> AsyncEngine:
        return create_async_engine(database_url, echo=True)

    @provide(scope=Scope.APP)
    def get_session_factory(self, engine: AsyncEngine) -> async_sessionmaker:
        return async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)

    @provide(scope=Scope.REQUEST)
    def get_unit_of_work(self, session_factory: async_sessionmaker) -> UnitOfWork:
        return SqlAlchemyUnitOfWork(session_factory)


class ServiceProvider(Provider):
    @provide(scope=Scope.REQUEST)
    def get_user_service(self, uow: UnitOfWork) -> UserService:
        return UserService(uow)

    @provide(scope=Scope.REQUEST)
    def get_admin_service(self, uow: UnitOfWork) -> AdminService:
        return AdminService(uow)

    @provide(scope=Scope.REQUEST)
    def get_payment_service(self, uow: UnitOfWork) -> PaymentService:
        return PaymentService(uow)