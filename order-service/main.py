from fastapi import FastAPI
from fastapi import Depends
from fastapi import HTTPException

from sqlalchemy.orm import Session

from database import SessionLocal
from database import engine

import requests

import models
import schemas

models.Base.metadata.create_all(bind=engine)

app = FastAPI()

def get_db():
    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()


@app.post(
    "/orders",
    response_model=schemas.OrderResponse
)
def create_order(
    order: schemas.OrderCreate,
    db: Session = Depends(get_db)
):

    inventory_response = requests.get(
        f"http://inventory-service:8001/products/{order.product_id}"
    )

    if inventory_response.status_code != 200:
        raise HTTPException(
            status_code=400,
            detail="Product not found"
        )

    reduce_response = requests.put(
        f"http://inventory-service:8001/products/{order.product_id}/reduce",
        params={"quantity": order.quantity}
    )

    if reduce_response.status_code != 200:
        raise HTTPException(
            status_code=400,
            detail="Inventory check failed"
        )

    payment_response = requests.post(
        "http://payment-service:8002/payments",
        json={
            "order_id": 0,
            "amount": order.amount
        }
    )

    if payment_response.status_code != 200:
        raise HTTPException(
            status_code=400,
            detail="Payment failed"
        )

    db_order = models.Order(
        user_id=order.user_id,
        product_id=order.product_id,
        quantity=order.quantity,
        amount=order.amount,
        status="SUCCESS"
    )

    db.add(db_order)

    db.commit()

    db.refresh(db_order)

    return db_order