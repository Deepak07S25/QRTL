
from sqlalchemy import URL, create_engine

from collections.abc import Generator

from sqlalchemy.orm import Session, sessionmaker

from app.core.config import settings


# Build the database URL safely.
database_url = URL.create(
    drivername="postgresql+psycopg",
    username=settings.db_user,
    password=settings.db_password.get_secret_value(),
    host=settings.db_host,
    port=settings.db_port,
    database=settings.db_name,
)


# Create the SQLAlchemy engine.
engine = create_engine(
    database_url,
    pool_pre_ping=True,
    echo=False,
)



# Create a reusable session factory.
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    expire_on_commit=False,
)


# FastAPI database dependency.
def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()
