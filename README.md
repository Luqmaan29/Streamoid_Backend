# Product Management Backend API

This is a backend service built with FastAPI for managing a product catalog. It allows uploading product data via CSV, listing products with pagination, and searching/filtering products.

## Features

- **CSV Upload**: Bulk upload product data from a CSV file.
    - Validates mandatory fields (SKU, Name, Brand).
    - Checks for duplicate SKUs.
    - Validates that Price is not greater than MRP.
    - Ensures Quantity is non-negative.
- **Product Listing**: Retrieve a list of products with pagination support.
- **Search & Filter**: Search products by Brand, Color, and Price range.

## Tech Stack

- **Language**: Python 3.x
- **Framework**: FastAPI
- **Database**: SQLite (via SQLAlchemy)
- **Server**: Uvicorn

## Installation

1.  **Clone the repository** (if applicable) or navigate to the project directory.

2.  **Create a virtual environment** (recommended):
    ```bash
    python -m venv venv
    source venv/bin/activate  # On Windows: venv\Scripts\activate
    ```

3.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

## Usage

1.  **Start the server**:
    ```bash
    uvicorn app:app --reload
    ```
    The server will start at `http://127.0.0.1:8000`.

2.  **Access the API Documentation**:
    FastAPI provides automatic interactive documentation. Open your browser and go to:
    - Swagger UI: `http://127.0.0.1:8000/docs`
    - ReDoc: `http://127.0.0.1:8000/redoc`

## API Endpoints

### 1. Upload CSV
- **URL**: `/upload`
- **Method**: `POST`
- **Description**: Uploads a CSV file containing product details.
- **Body**: `multipart/form-data` with a `file` field.
- **CSV Format**:
    - `sku` (Required, Unique)
    - `name` (Required)
    - `brand` (Required)
    - `price` (Integer)
    - `mrp` (Integer)
    - `quantity` (Integer)
    - `color` (String)
    - `size` (String)

### 2. List Products
- **URL**: `/products`
- **Method**: `GET`
- **Query Parameters**:
    - `page`: Page number (default: 1)
    - `limit`: Number of items per page (default: 10)

### 3. Search Products
- **URL**: `/products/search`
- **Method**: `GET`
- **Query Parameters**:
    - `brand`: Filter by brand name (case-insensitive)
    - `color`: Filter by color (case-insensitive)
    - `minPrice`: Minimum price
    - `maxPrice`: Maximum price

## Screenshots

### Upload API
![Upload API 1](images/upload1.png)
![Upload API 2](images/upload2.png)

### Get Products API
![Get Products 1](images/get1.png)
![Get Products 2](images/get2.png)

### Search API
![Search API 1](images/search1.png)
![Search API 2](images/search2.png)

