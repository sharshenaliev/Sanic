import hashlib


def check_signature(secret_key: str, data: dict):
    full_string = f"{data['account_id']}{data['amount']}{data['transaction_id']}{data['user_id']}{secret_key}"
    signature = hashlib.sha256(full_string.encode()).hexdigest()
    return signature == data['signature']
