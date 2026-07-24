from services.payment import process_payment
from services.inventory import reserve_item

def checkout(cart_id: str, user_id: str):
    reserve_item(cart_id)
    return process_payment(user_id, cart_id)
