
from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """
    Shared declarative base for all database models.
    All SQLAlchemy entities inherit from this class.
    """

    pass
