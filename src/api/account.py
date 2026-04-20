from sanic import Blueprint, json
from sanic_ext import validate, openapi

from src.schemas import AccountSchema, AccountList
from src.auth import protected, protected_admin
from src.service import get_accounts


account_api = Blueprint("account", url_prefix="/account")


@account_api.get("/")
@openapi.definition(
    response={
        "application/json": AccountList.model_json_schema(
            ref_template="#/components/schemas/{model}"
        )
    },
)
@protected
async def get_my_accounts(request):
    accounts = await get_accounts(request.ctx.session, user_id=request.ctx.user_id)
    account_list = AccountList(
        items=[AccountSchema.model_validate(account) for account in accounts]
    ).model_dump()
    return json(account_list)
