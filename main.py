from fastapi import FastAPI, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
import csv
from typing import List, Tuple, Dict, Any, Optional
from database import Base, engine, get_db
from models import Product

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Streamoid Backend")

def parse_csv(contents: bytes) -> List[Dict[str, str]]:
    text = contents.decode("utf-8").splitlines()
    reader = csv.DictReader(text)
    return list(reader)

def validate_row(row: Dict[str, str]) -> Tuple[Optional[Product], Optional[str]]:
    sku = row.get("sku")
    name = row.get("name")
    brand = row.get("brand")
    if not (sku and name and brand):
        return None, "Missing mandatory fields"

    try:
        price = int(row.get("price", 0))
        mrp = int(row.get("mrp", 0))
        quantity = int(row.get("quantity", 0))
    except ValueError:
        return None, "Price, MRP or quantity not integer"

    if price > mrp:
        return None, "Price greater than MRP"
    if quantity < 0:
        return None, "Negative quantity"

    prod = Product(
        sku=sku,
        name=name,
        brand=brand.lower(),
        color=(row.get("color") or "").lower(),
        size=row.get("size") or "",
        mrp=mrp,
        price=price,
        quantity=quantity
    )
    return prod, None

@app.post("/upload")
async def upload_csv(file: UploadFile = File(...), db: Session = Depends(get_db)):
    contents = await file.read()
    rows = parse_csv(contents)

    products_to_add: List[Product] = []
    failed: List[Dict[str, Any]] = []
    stored = 0

    for idx, row in enumerate(rows, start=1):
        prod, error = validate_row(row)
        if error:
            failed.append({"row_number": idx, "row": row, "error": error})
            continue

        # Duplicate SKU?
        if db.query(Product).filter(Product.sku == prod.sku).first():
            failed.append({"row_number": idx, "row": row, "error": "SKU already exists"})
            continue

        products_to_add.append(prod)

    if products_to_add:
        db.add_all(products_to_add)
        db.commit()
        stored = len(products_to_add)

    return {"stored": stored, "failed": failed}

@app.get("/products")
def get_products(page: int = 1, limit: int = 10, db: Session = Depends(get_db)):
    offset = (page - 1) * limit
    return db.query(Product).offset(offset).limit(limit).all()

@app.get("/products/search")
def search_products(
    brand: Optional[str] = None,
    color: Optional[str] = None,
    minPrice: Optional[int] = None,
    maxPrice: Optional[int] = None,
    db: Session = Depends(get_db),
):
    query = db.query(Product)
    if brand:
        query = query.filter(Product.brand.ilike(f"%{brand}%"))
    if color:
        query = query.filter(Product.color.ilike(f"%{color}%"))
    if minPrice is not None:
        query = query.filter(Product.price >= minPrice)
    if maxPrice is not None:
        query = query.filter(Product.price <= maxPrice)
    return query.all()
