# inventory_service/consumer.py
import redis
import json
import time
from product import Product

r = redis.Redis(host="localhost", port=6379, db=1)
stream_key = "refund_order"
group = "inventory-group"

try:
    r.xgroup_create(stream_key, group, id="$", mkstream=True)
except redis.exceptions.ResponseError:
    print("Group already exists")

print("[Inventory Consumer] Listening for refund_order stream...")

while True:
    try:
        messages = r.xread_group(
            group, "inventory-consumer-1", {stream_key: ">"}, count=1, block=5000
        )
        for stream, msgs in messages:
            for msg_id, msg_data in msgs:
                data = {k.decode(): v.decode() for k, v in msg_data.items()}
                print(f"[Inventory] Processing refund: {data}")
                Product.update_quantity(data["product_id"], int(data["quantity"]))
                r.xack(stream_key, group, msg_id)
    except Exception as e:
        print("Error:", e)
    time.sleep(1)
