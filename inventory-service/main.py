from fastapi import FastAPI
from fastapi import Depends
from fastapi import HTTPException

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
    "/products",
    response_model=schemas.ProductResponse
)
def create_product(
    product: schemas.ProductCreate,
    db: Session = Depends(get_db)
):

    db_product = models.Product(
        name=product.name,
        quantity=product.quantity
    )

    db.add(db_product)

    db.commit()

    db.refresh(db_product)

    return db_product


@app.get(
    "/products/{product_id}",
    response_model=schemas.ProductResponse
)
def get_product(
    product_id: int,
    db: Session = Depends(get_db)
):

    product = (
        db.query(models.Product)
        .filter(models.Product.id == product_id)
        .first()
    )

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    return product


@app.get("/products")
def list_products(
    db: Session = Depends(get_db)
):
    return db.query(models.Product).all()


@app.put("/products/{product_id}/reduce")
def reduce_stock(
    product_id: int,
    quantity: int,
    db: Session = Depends(get_db)
):

    product = (
        db.query(models.Product)
        .filter(models.Product.id == product_id)
        .first()
    )

    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    if product.quantity < quantity:
        raise HTTPException(
            status_code=400,
            detail="Insufficient stock"
        )

    product.quantity -= quantity

    db.commit()

    db.refresh(product)

    return {
        "message": "Stock updated",
        "remaining": product.quantity
    }