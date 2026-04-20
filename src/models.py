import enum
import uuid

from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, Enum, Numeric, Boolean
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.orm import relationship


class Base(DeclarativeBase):
    __abstract__ = True

    id = Column(Integer, primary_key=True, index=True)


class Status(enum.Enum):
    ADMIN = "ADMIN"
    USER = "USER"


class User(Base):
    __tablename__ = "users"

    email = Column(String, unique=True, index=True)
    password = Column(String)
    full_name = Column(String)
    status = Column(Enum(Status), default=Status.USER)
    accounts = relationship("Account", back_populates="user")
    transactions = relationship("Transaction", back_populates="user")


class Account(Base):
    __tablename__ = "accounts"

    name = Column(String)
    balance = Column(Numeric(precision=10, scale=2))
    user_id = Column(Integer, ForeignKey("users.id"))
    user = relationship("User", back_populates="accounts")
    transactions = relationship("Transaction", back_populates="account")


class Transaction(Base):
    __tablename__ = "transactions"

    transaction_id = Column(UUID(as_uuid=True), default=uuid.uuid4, unique=True, index=True)
    amount = Column(Numeric(precision=10, scale=2))
    account_id = Column(Integer, ForeignKey("accounts.id"))
    account = relationship("Account", back_populates="transactions")
    user_id = Column(Integer, ForeignKey("users.id"))
    user = relationship("User", back_populates="transactions")
