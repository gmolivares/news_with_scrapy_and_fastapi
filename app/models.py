from sqlmodel import SQLModel, Field
from typing import Optional

class Product(SQLModel, table=True):
    __tablename__ = "products"
    
    id: Optional[int] = Field(default=None, primary_key=True)
    title: str
    url: str
    img: str
    date_published: str
    description: str