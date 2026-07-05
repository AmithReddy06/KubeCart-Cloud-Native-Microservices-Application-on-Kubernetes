from pydantic import BaseModel


class ProductCreate(BaseModel):
    name: str
    quantity: int


class ProductResponse(BaseModel):
    id: int
    name: str
    quantity: int

    class Config:
        from_attributes = True