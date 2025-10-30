from fastapi import APIRouter, HTTPException, status, Depends
from sqlmodel import Session, select
from ..models import Product
from ..db import get_session

router = APIRouter(prefix="/news", tags=["news"])

@router.get("/", response_model=list[Product], status_code=status.HTTP_200_OK)
async def get_all_news(session: Session = Depends(get_session)):
    """Obtener todas las noticias de la base de datos"""
    products = session.exec(select(Product)).all()
    return products

@router.get("/{product_id}", response_model=Product, status_code=status.HTTP_200_OK)
async def get_news_by_id(product_id: int, session: Session = Depends(get_session)):
    """Obtener una noticia por su ID"""
    product = session.get(Product, product_id)
    if not product:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return product

@router.get("/search/", response_model=list[Product], status_code=status.HTTP_200_OK)
async def search_news(name: str = None, session: Session = Depends(get_session)):
    """Buscar noticias por nombre"""
    if name:
        query = select(Product).where(Product.title.contains(name))
        products = session.exec(query).all()
    else:
        products = session.exec(select(Product)).all()
    return products