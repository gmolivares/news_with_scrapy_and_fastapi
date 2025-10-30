# Define your item pipelines here
#
# Don't forget to add your pipeline to the ITEM_PIPELINES setting
# See: https://docs.scrapy.org/en/latest/topics/item-pipeline.html


# useful for handling different item types with a single interface
from itemadapter import ItemAdapter


import sqlite3
import os

class SQLitePipeline:
    def __init__(self):
        # Obtener la ruta base del proyecto
        base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        # Construir la ruta a la carpeta app
        app_dir = os.path.join(base_dir, '/mnt/c/Users/cris_/Documents/Platzy/proyecto personal/fastapi_project/app')
        
        # Crear la carpeta app si no existe
        if not os.path.exists(app_dir):
            os.makedirs(app_dir)
        
        # Ruta completa a la base de datos en la carpeta app
        db_path = os.path.join(app_dir, 'products.db')
        
        self.con = sqlite3.connect(db_path)
        self.cur = self.con.cursor()
        self.cur.execute("""
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY,
                title TEXT,
                img TEXT,
                url TEXT,
                date_published TEXT,
                description TEXT            
            )
        """)
        self.con.commit()

    def process_item(self, item, spider):
        self.cur.execute("""
            INSERT INTO products (title, img, url,date_published,description) VALUES (?, ?, ?, ?, ?)
        """, (
            item.get('title'),
            item.get('img'),
            item.get('url'),
            item.get('date_published'),
            item.get('description'),

        ))
        self.con.commit()
        return item

    def close_spider(self, spider):
        self.con.close()