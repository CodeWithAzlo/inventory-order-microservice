# inventory_service/main.py
from fastapi import FastAPI
import redis
import uuid
import json
from pydantic import BaseModel

app = FastAPI(title="Inventory Microservice", version="1.0.0")

# Connect to Redis
r = redis.Redis(host="localhost", port=6379, db=0)


class ProductModel(BaseModel):
    name: str
    price: float
    quantity: int


@app.post("/products")
def create_product(product: ProductModel):
    product_id = str(uuid.uuid4())
    product_data = product.model_dump()
    product_data["id"] = product_id
    r.set(f"product:{product_id}", json.dumps(product_data))
    return {"message": "Product created", "product": product_data}


@app.get("/products")
def get_all_products():
    keys = r.keys("product:*")
    products = [json.loads(r.get(key)) for key in keys]
    return {"products": products}


@app.get("/products/{product_id}")
def get_product(product_id: str):
    product = r.get(f"product:{product_id}")
    if product:
        return {"product": json.loads(product)}
    return {"error": "Product not found"}


@app.delete("/products/{product_id}")
def delete_product(product_id: str):
    if r.delete(f"product:{product_id}"):
        return {"message": "Product deleted"}
    return {"error": "Product not found"}
