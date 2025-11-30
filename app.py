from fastapi import FastAPI, UploadFile, File, Depends, HTTPException
from sqlalchemy.orm import Session
import csv
from database import Base, engine, get_db
from models import Product

# Create tables if they don't exist
Base.metadata.create_all(bind=engine)

app = FastAPI(title="Streamoid Backend")

# ------------------- CSV UPLOAD -------------------
@app.post("/upload")
async def upload_csv(file: UploadFile = File(...), db: Session = Depends(get_db)):
    try:
        contents = await file.read()
        decoded = contents.decode("utf-8").splitlines()
        reader = csv.DictReader(decoded)

        stored = 0
        failed = []

        for row in reader:
            try:
                # Mandatory fields check
                if not row.get("sku") or not row.get("name") or not row.get("brand"):
                    failed.append({"row": row, "error": "Missing mandatory fields"})
                    continue

                # Check for duplicate SKU
                existing = db.query(Product).filter(Product.sku == row["sku"]).first()
                if existing:
                    failed.append({"row": row, "error": "SKU already exists"})
                    continue

                price = int(row.get("price", 0))
                mrp = int(row.get("mrp", 0))
                quantity = int(row.get("quantity", 0))

                if price > mrp:
                    failed.append({"row": row, "error": "Price greater than MRP"})
                    continue
                if quantity < 0:
                    failed.append({"row": row, "error": "Negative quantity"})
                    continue

                # Save product
                product = Product(
                    sku=row["sku"],
                    name=row["name"],
                    brand=row["brand"].lower(),
                    color=row.get("color", "").lower(),
                    size=row.get("size", ""),
                    mrp=mrp,
                    price=price,
                    quantity=quantity
                )

                db.add(product)
                stored += 1

            except Exception as e:
                failed.append({"row": row, "error": str(e)})

        db.commit()
        return {"stored": stored, "failed": failed}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload failed: {str(e)}")


# ------------------- GET PRODUCTS (PAGINATION) -------------------
@app.get("/products")
def get_products(page: int = 1, limit: int = 10, db: Session = Depends(get_db)):
    skip = (page - 1) * limit
    products = db.query(Product).offset(skip).limit(limit).all()
    return products


# ------------------- SEARCH PRODUCTS -------------------
@app.get("/products/search")
def search_products(
    brand: str = None,
    color: str = None,
    minPrice: int = None,
    maxPrice: int = None,
    db: Session = Depends(get_db)
):
    query = db.query(Product)
    
    # Case-insensitive search for brand and color
    if brand:
        query = query.filter(Product.brand.ilike(f"%{brand}%"))
    if color:
        query = query.filter(Product.color.ilike(f"%{color}%"))

    if minPrice is not None:
        query = query.filter(Product.price >= minPrice)
    if maxPrice is not None:
        query = query.filter(Product.price <= maxPrice)

    results = query.all()
    return results
