from services.audit import log_transaction

def process_payment(user_id: str, cart_id: str):
    log_transaction(user_id, cart_id)
    return {"status": "paid", "user_id": user_id}
