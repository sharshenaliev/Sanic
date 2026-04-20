from datetime import datetime, timedelta, timezone

from sanic import Blueprint, json
from sanic_ext import validate, openapi
from sqlalchemy import select

from src.schemas import (
    LoginSchema, UserSchema, ErrorResponse, UserCreateSchema, UserUpdateSchema, UserList, UserAdminSchema,
)
from src.auth import check_password, protected, protected_admin, get_password_hash
from src.service import get_user, create_user, update_user, delete_user, get_users

user_api = Blueprint("user", url_prefix="/user")


@user_api.post("/login")
@openapi.definition(
    body={
        "application/json": LoginSchema.model_json_schema(
            ref_template="#/components/schemas/{model}"
        )
    },
)
@validate(json=LoginSchema)
async def do_login(request, body: LoginSchema):
    user = await get_user(request.ctx.session, email=body.email)
    if user:
        token = check_password(request, user, body.password)
        if token:
            return json({"token": token})
    return json(ErrorResponse(message="User is not found.").model_dump(), 404)


@user_api.get("/me")
@openapi.definition(
    response={
        "application/json": UserSchema.model_json_schema(
            ref_template="#/components/schemas/{model}"
        )
    },
)
@protected
async def get_user_info(request):
    user = await get_user(request.ctx.session, id=request.ctx.user_id)
    if user:
        user_schema = UserSchema.model_validate(user)
        return json(user_schema.model_dump())
    return json(ErrorResponse(message="User is not found.").model_dump(), 404)


@user_api.post("/")
@openapi.definition(
    body={
        "application/json": UserCreateSchema.model_json_schema(
            ref_template="#/components/schemas/{model}"
        )
    },
)
@protected_admin
@validate(json=UserCreateSchema)
async def create_new_user(request, body: UserCreateSchema):
    user = await get_user(request.ctx.session, email=body.email)
    if not user:
        body.password = get_password_hash(body.password)
        new_user = await create_user(request.ctx.session, **body.model_dump())
        user_schema = UserSchema.model_validate(new_user)
        return json(user_schema.model_dump())
    return json(ErrorResponse(message="This User is already existed.").model_dump(), 404)


@user_api.put("/<user_id>")
@openapi.definition(
    body={
        "application/json": UserCreateSchema.model_json_schema(
            ref_template="#/components/schemas/{model}"
        )
    },
)
@protected_admin
@validate(json=UserCreateSchema)
async def update_user_fully(request, user_id: int, body: UserCreateSchema):
    user = await get_user(request.ctx.session, id=user_id)
    if not user:
        return json(ErrorResponse(message="This User is not existed.").model_dump(), 404)
    body.password = get_password_hash(body.password)
    updated_user = await update_user(request.ctx.session, user_id, **body.model_dump())
    user_schema = UserSchema.model_validate(updated_user)
    return json(user_schema.model_dump())


@user_api.patch("/<user_id>")
@openapi.definition(
    body={
        "application/json": UserUpdateSchema.model_json_schema(
            ref_template="#/components/schemas/{model}"
        )
    },
)
@protected_admin
@validate(json=UserUpdateSchema)
async def update_user_partially(request, user_id: int, body: UserUpdateSchema):
    user = await get_user(request.ctx.session, id=user_id)
    if not user:
        return json(ErrorResponse(message="This User is not existed.").model_dump(), 404)
    if body.password:
        body.password = get_password_hash(body.password)
    updated_user = await update_user(request.ctx.session, user_id, **body.model_dump(exclude_unset=True))
    user_schema = UserSchema.model_validate(updated_user)
    return json(user_schema.model_dump())


@user_api.delete("/<user_id>")
@protected_admin
async def delete_user_api(request, user_id: int):
    user = await get_user(request.ctx.session, id=user_id)
    if not user:
        return json(ErrorResponse(message="This User is not existed.").model_dump(), 404)
    await delete_user(request.ctx.session, user_id)
    return json({"message": "User has been deleted."}, 204)


@user_api.get("/")
@openapi.definition(
    response={
        "application/json": UserList.model_json_schema(
            ref_template="#/components/schemas/{model}"
        )
    },
)
@protected_admin
async def get_users_with_accounts(request):
    users = await get_users(request.ctx.session)
    users_list = UserList(
        items=[UserAdminSchema.model_validate(user) for user in users]
    ).model_dump()
    return json(users_list)
