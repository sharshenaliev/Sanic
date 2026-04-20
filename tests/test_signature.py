import pytest
import hashlib


@pytest.mark.asyncio
async def test_signature(payload, secret_key):
    string = (
        f"{payload['account_id']}{payload['amount']}{payload['transaction_id']}{payload['user_id']}{secret_key}"
    )
    assert hashlib.sha256(string.encode()).hexdigest() == payload['signature']
