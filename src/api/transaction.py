from sanic import Blueprint, json
from sanic_ext import validate, openapi

from src.schemas import TransactionSchema, TransactionList
from src.auth import protected, protected_admin
from src.service import get_transactions


transaction_api = Blueprint("transaction", url_prefix="/transaction")


@transaction_api.get("/")
@openapi.definition(
    response={
        "application/json": TransactionList.model_json_schema(
            ref_template="#/components/schemas/{model}"
        )
    },
)
@protected
async def get_my_transactions(request):
    transactions = await get_transactions(request.ctx.session, user_id=request.ctx.user_id)
    transaction_list = TransactionList(
        items=[TransactionSchema.model_validate(transaction) for transaction in transactions]
    ).model_dump()
    return json(transaction_list)
