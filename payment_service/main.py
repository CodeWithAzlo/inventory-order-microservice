# payment_service/main.py
from fastapi import FastAPI
import redis
from pydantic import BaseModel

app = FastAPI(title="Payment Microservice", version="1.0.0")
r = redis.Redis(host="localhost", port=6379, db=1) # use a different db for microservices i am using the same


class RefundRequest(BaseModel):
    product_id: str
    quantity: int


@app.post("/refund")
def refund_product(refund: RefundRequest):
    try:
        refund_data = {
            "product_id": refund.product_id,
            "quantity": str(refund.quantity),
        }
        r.xadd("refund_order", refund_data)
        return {"message": "Refund request sent", "data": refund_data}
    except Exception as e:
        return {"error": str(e)}
