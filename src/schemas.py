from decimal import Decimal

from pydantic import BaseModel, EmailStr
from sanic_ext import openapi
from typing import List
from uuid import UUID

from src.models import Status


class ErrorResponse(BaseModel):
    message: str


@openapi.component()
class LoginSchema(BaseModel):
    email: EmailStr
    password: str


@openapi.component()
class UserCreateSchema(BaseModel):
    email: EmailStr
    full_name: str
    status: Status
    password: str


@openapi.component()
class UserUpdateSchema(BaseModel):
    email: EmailStr | None = None
    full_name: str | None = None
    status: Status | None = None
    password: str | None = None


@openapi.component()
class UserSchema(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    status: str

    class Config:
        from_attributes = True


@openapi.component()
class AccountSchema(BaseModel):
    name: str
    balance: Decimal

    class Config:
        from_attributes = True


class AccountList(BaseModel):
    items: List[AccountSchema]


@openapi.component()
class UserAdminSchema(UserSchema):
    accounts: List[AccountSchema]


class UserList(BaseModel):
    items: List[UserAdminSchema]


@openapi.component()
class TransactionSchema(BaseModel):
    is_ready: bool
    amount: Decimal
    account: AccountSchema
    user: UserSchema

    class Config:
        from_attributes = True


class TransactionList(BaseModel):
    items: List[TransactionSchema]


@openapi.component()
class WebHookSchema(BaseModel):
    transaction_id: UUID
    user_id: int
    account_id: int
    amount: Decimal
    signature: str
