from routers.api import handle_checkout_request

if __name__ == "__main__":
    print(handle_checkout_request({"cart_id": "c1", "user_id": "u1"}))
