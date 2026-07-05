from fastapi import FastAPI
from fastapi import Depends

from sqlalchemy.orm import Session

from database import SessionLocal
from database import engine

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
    "/payments",
    response_model=schemas.PaymentResponse
)
def create_payment(
    payment: schemas.PaymentCreate,
    db: Session = Depends(get_db)
):

    db_payment = models.Payment(
        order_id=payment.order_id,
        amount=payment.amount,
        status="SUCCESS"
    )

    db.add(db_payment)

    db.commit()

    db.refresh(db_payment)

    return db_payment


@app.get(
    "/payments/{payment_id}",
    response_model=schemas.PaymentResponse
)
def get_payment(
    payment_id: int,
    db: Session = Depends(get_db)
):

    payment = (
        db.query(models.Payment)
        .filter(models.Payment.id == payment_id)
        .first()
    )

    return payment


@app.get("/payments")
def list_payments(
    db: Session = Depends(get_db)
):
    return db.query(models.Payment).all()