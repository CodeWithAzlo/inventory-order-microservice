# inventory_service/product.py
import redis
import json

r = redis.Redis(host="localhost", port=6379, db=0)


class Product:
    @staticmethod
    def get(product_id):
        product_data = r.get(f"product:{product_id}")
        if product_data:
            return json.loads(product_data)
        return None

    @staticmethod
    def update_quantity(product_id, quantity):
        product = Product.get(product_id)
        if product:
            product["quantity"] += quantity
            r.set(f"product:{product_id}", json.dumps(product))
