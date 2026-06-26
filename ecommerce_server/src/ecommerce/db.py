from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, Session


class Base(DeclarativeBase):
    pass


def get_engine(db_path: str = "ecommerce.db"):
    return create_engine(f"sqlite:///{db_path}", echo=False)


def get_db(engine=None):
    if engine is None:
        engine = get_engine()
    with Session(engine) as session:
        yield session
