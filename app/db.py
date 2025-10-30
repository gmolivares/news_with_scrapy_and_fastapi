from sqlmodel import create_engine, Session
import os
from pathlib import Path

# Obtener la ruta absoluta al directorio donde está este archivo (db.py)
current_dir = Path(__file__).parent

# Construir la ruta completa a la base de datos
db_path = current_dir / "products.db"

# Crear la URL de conexión
sqlite_url = f"sqlite:///{db_path}"

engine = create_engine(sqlite_url, echo=True)

def get_session():
    with Session(engine) as session:
        yield session