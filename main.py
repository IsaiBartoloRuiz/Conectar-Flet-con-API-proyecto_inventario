from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from supabase import create_client, Client
from datetime import date
from typing import Optional
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

supabase: Client = create_client(
    os.getenv("SUPABASE_URL"),
    os.getenv("SUPABASE_KEY")
)

class Product(BaseModel):
    name: str
    quantity: int
    ingreso_date: date
    min_stock: int
    max_stock: int

class ProductUpdate(BaseModel):
    name: Optional[str] = None
    quantity: Optional[int] = None
    ingreso_date: Optional[date] = None
    min_stock: Optional[int] = None
    max_stock: Optional[int] = None

@app.get("/products/")
def list_products(limit: int = 20, offset: int = 0):
    response = supabase.table("products").select("*").range(offset, offset + limit - 1).execute()
    return response.data

@app.get("/products/{product_id}")
def get_product(product_id: str):
    response = supabase.table("products").select("*").eq("id", product_id).execute()
    if not response.data:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return response.data[0]

@app.post("/products/")
def create_product(product: Product):
    data = product.model_dump()
    data["ingreso_date"] = str(data["ingreso_date"])
    response = supabase.table("products").insert(data).execute()
    return response.data[0]

@app.put("/products/{product_id}")
def update_product(product_id: str, product: ProductUpdate):
    data = {k: v for k, v in product.model_dump().items() if v is not None}
    if "ingreso_date" in data:
        data["ingreso_date"] = str(data["ingreso_date"])
    response = supabase.table("products").update(data).eq("id", product_id).execute()
    if not response.data:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return response.data[0]

@app.delete("/products/{product_id}")
def delete_product(product_id: str):
    response = supabase.table("products").delete().eq("id", product_id).execute()
    if not response.data:
        raise HTTPException(status_code=404, detail="Producto no encontrado")
    return {"message": "Producto eliminado"}
