from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from dishka import make_async_container
from dishka.integrations.fastapi import setup_dishka
from passlib.context import CryptContext
from sqlalchemy.ext.asyncio import async_sessionmaker


from src.infrastructure.database.models import UserOrm
from src.infrastructure.dishka_providers import DatabaseProvider, ServiceProvider
from src.infrastructure.settings import settings
from src.presentation.api import users, admins, payments, auth

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


async def create_default_admin(session_factory):
    async with session_factory() as session:
        from sqlalchemy import select
        result = await session.execute(select(UserOrm).where(UserOrm.is_admin == True))
        admin = result.scalar_one_or_none()

        if not admin:
            hashed_password = pwd_context.hash(settings.ADMIN_PASSWORD)
            admin = UserOrm(
                email=settings.ADMIN_EMAIL,
                full_name="Admin",
                hashed_password=hashed_password,
                is_admin=True
            )
            session.add(admin)
            await session.commit()
            print("Default admin user created successfully!")
        else:
            print("Admin user already exists.")


@asynccontextmanager
async def lifespan(app: FastAPI):
    container = make_async_container(DatabaseProvider(), ServiceProvider())

    session_factory = await container.get(async_sessionmaker)
    await create_default_admin(session_factory)

    await container.close()
    yield


app = FastAPI(title="Payment System API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

container = make_async_container(DatabaseProvider(), ServiceProvider())
setup_dishka(container, app)

app.include_router(auth.router, prefix="/api/v1/auth", tags=["auth"])
app.include_router(users.router, prefix="/api/v1/users", tags=["users"])
app.include_router(admins.router, prefix="/api/v1/admins", tags=["admins"])
app.include_router(payments.router, prefix="/api/v1/payments", tags=["payments"])
