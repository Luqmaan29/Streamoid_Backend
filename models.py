from sqlalchemy import Column, Integer, String
from database import Base

class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    sku = Column(String, unique=True, index=True)
    name = Column(String)
    brand = Column(String)
    color = Column(String)
    size = Column(String)
    mrp = Column(Integer)
    price = Column(Integer)
    quantity = Column(Integer)
