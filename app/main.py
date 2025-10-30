from fastapi import FastAPI, Request
from time import time
from contextlib import asynccontextmanager
from .db import engine, get_session
from . import models
from .routers import news
import os
from pathlib import Path

# Verificar si la base de datos existe antes de intentar crear tablas
db_path = Path(__file__).parent / "products.db"
database_exists = db_path.exists()

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Solo crear tablas si la base de datos no existe
    if not database_exists:
        models.SQLModel.metadata.create_all(engine)
        print("Base de datos creada con las tablas necesarias")
    else:
        # Verificar si la tabla products existe
        from sqlalchemy import inspect
        inspector = inspect(engine)
        if 'products' not in inspector.get_table_names():
            models.SQLModel.metadata.create_all(engine)
            print("Tabla 'products' creada en base de datos existente")
        else:
            print("Base de datos y tabla 'products' ya existen")
    
    yield

app = FastAPI(lifespan=lifespan)

@app.middleware("http")
async def log_request_time(request: Request, call_next):
    start_time = time()
    response = await call_next(request)
    process_time = time() - start_time
    print(f"Request: {request.url} completed in: {process_time:.4f} seconds")
    return response

app.include_router(news.router)