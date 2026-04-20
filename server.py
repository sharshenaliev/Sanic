from sanic import Sanic

from src.database import inject_session, close_session
from src.cors import add_cors_headers
from src.options import setup_options
from src.config import settings

from src.api.user import user_api
from src.api.account import account_api
from src.api.transaction import transaction_api
from src.api.webhook import webhook_api

from db_init import init_db

app = Sanic("AuthApp")
app.ext.openapi.add_security_scheme(
    "token",
    "http",
    scheme="bearer",
    bearer_format="JWT",
)
app.ext.openapi.secured("token")

app.config.SECRET = settings.secret_key
app.config.TOKEN_EXPIRATION = settings.token_expiration

app.blueprint(user_api)
app.blueprint(account_api)
app.blueprint(transaction_api)
app.blueprint(webhook_api)

app.register_listener(setup_options, "before_server_start")
app.register_listener(init_db, "before_server_start")

app.register_middleware(add_cors_headers, "response")
app.register_middleware(inject_session, "request")
app.register_middleware(close_session, "response")
