from sqlalchemy import create_engine

from app.core.config import DATABASE_URL, SQLALCHEMY_ECHO

_connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(
    DATABASE_URL,
    echo=SQLALCHEMY_ECHO,
    connect_args=_connect_args,
    pool_pre_ping=True,
)
