from routers.checkout import checkout

def handle_checkout_request(payload: dict):
    return checkout(payload["cart_id"], payload["user_id"])
