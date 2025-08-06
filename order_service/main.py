from fastapi import FastAPI, HTTPException
from redis_om import get_redis_connection, HashModel
from pydantic import BaseModel
import requests
import time

app = FastAPI()

redis = get_redis_connection(host="localhost", port=6379, decode_responses=True)


# Order model
class Order(HashModel):
    product_id: str
    price: float
    fee: float
    total: float
    quantity: int
    status: str  # pending, completed, etc.

    class Meta:
        database = redis


# BaseModel for request
class OrderRequest(BaseModel):
    product_id: str
    quantity: int


# Function to get product from product service
def get_product(product_id: str):
    try:
        response = requests.get(f"http://localhost:8000/products/{product_id}")
        if response.status_code == 200:
            return response.json()
        else:
            return None
    except Exception as e:
        print("Error fetching product:", e)
        return None


# Endpoint to create order
@app.post("/orders")
def create_order(order_req: OrderRequest):
    product = get_product(order_req.product_id)

    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    order = Order(
        product_id=order_req.product_id,
        price=product["price"],
        fee=0.2 * product["price"],
        total=1.2 * product["price"],
        quantity=order_req.quantity,
        status="pending",
    )
    order.save()

    # Simulate processing time
    time.sleep(2)

    # Publish order completion
    redis.xadd("order_completed", order.model_dump(), "*")
    return order
