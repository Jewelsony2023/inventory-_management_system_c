"""
Product Endpoints
"""
from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
import logging

from app.core.database import get_db
from app.models.product import Product
from app.schemas.product import ProductCreate, ProductUpdate, ProductResponse

router = APIRouter()
logger = logging.getLogger(__name__)


@router.get("/", response_model=List[ProductResponse])
async def read_products(
    skip: int = 0,
    limit: int = 100,
    search: str = Query(None, description="Search by SKU or name"),
    category: str = Query(None, description="Filter by category"),
    active_only: bool = Query(True, description="Filter by active status"),
    db: Session = Depends(get_db)
) -> Any:
    """
    Retrieve products with filtering and pagination
    """
    query = db.query(Product)

    if active_only:
        query = query.filter(Product.is_active == True)

    if search:
        search_term = f"%{search}%"
        query = query.filter(
            (Product.sku.ilike(search_term)) |
            (Product.name.ilike(search_term))
        )

    if category:
        query = query.filter(Product.category.ilike(f"%{category}%"))

    products = query.offset(skip).limit(limit).all()
    return products


@router.post("/", response_model=ProductResponse)
async def create_product(
    product_in: ProductCreate,
    db: Session = Depends(get_db)
) -> Any:
    """
    Create new product
    """
    # Check if SKU already exists
    product = db.query(Product).filter(Product.sku == product_in.sku).first()
    if product:
        raise HTTPException(
            status_code=400,
            detail="The product with this SKU already exists in the system.",
        )

    product = Product(**product_in.dict())
    db.add(product)
    db.commit()
    db.refresh(product)

    logger.info(f"New product created: {product.sku}")
    return product


@router.get("/{product_id}", response_model=ProductResponse)
async def read_product(
    product_id: str,
    db: Session = Depends(get_db)
) -> Any:
    """
    Get product by ID
    """
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )
    return product


@router.put("/{product_id}", response_model=ProductResponse)
async def update_product(
    product_id: str,
    product_in: ProductUpdate,
    db: Session = Depends(get_db)
) -> Any:
    """
    Update product
    """
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    update_data = product_in.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(product, field, value)

    db.commit()
    db.refresh(product)

    logger.info(f"Product updated: {product.sku}")
    return product


@router.delete("/{product_id}")
async def delete_product(
    product_id: str,
    db: Session = Depends(get_db)
) -> Any:
    """
    Delete product (soft delete)
    """
    product = db.query(Product).filter(Product.id == product_id).first()
    if not product:
        raise HTTPException(
            status_code=404,
            detail="Product not found"
        )

    product.is_active = False
    db.commit()

    logger.info(f"Product deleted: {product.sku}")
    return {"message": "Product deleted successfully"}