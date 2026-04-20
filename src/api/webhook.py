from sanic import Blueprint, json
from sanic_ext import validate, openapi

from src.schemas import WebHookSchema, ErrorResponse
from src.utils import check_signature
from src.service import get_user, get_or_create_account, get_or_create_transaction


webhook_api = Blueprint("webhook", url_prefix="/webhook")


@webhook_api.post("/")
@openapi.definition(
    body={
        "application/json": WebHookSchema.model_json_schema(
            ref_template="#/components/schemas/{model}"
        )
    },
)
@validate(WebHookSchema)
async def handle_webhook(request, body: WebHookSchema):

    if not check_signature(request.app.config.SECRET, body.model_dump()):
        return json(ErrorResponse(message="Signature is not right.").model_dump(), 404)
    user = await get_user(request.ctx.session, id=body.user_id)
    if not user:
        return json(ErrorResponse(message="User is not found.").model_dump(), 404)

    account = await get_or_create_account(
        request.ctx.session, account_id=str(body.account_id), user_id=body.user_id
    )
    transaction = await get_or_create_transaction(
        request.ctx.session, account_id=account.id,
        transaction_id=body.transaction_id, user_id=body.user_id, amount=body.amount
    )
    if transaction:
        account.balance += transaction.amount
        await request.ctx.session.commit()
        return json({"message": "Transaction was proceed."})
    else:
        await request.ctx.session.rollback()
        return json(ErrorResponse(message="Transaction has already been proceed.").model_dump(), 202)
