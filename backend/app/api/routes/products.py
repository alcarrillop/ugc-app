from fastapi import APIRouter, Depends, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.brand import Brand
from app.models.product import Product
from app.models.user import User
from app.schemas.product import ProductCreate, ProductResponse
from app.services.storage_service import upload_product_image

router = APIRouter(prefix="/brands/{brand_id}/products", tags=["products"])


def _get_brand(brand_id: int, user: User, db: Session) -> Brand:
    brand = db.query(Brand).filter(Brand.id == brand_id, Brand.owner_id == user.id).first()
    if not brand:
        raise HTTPException(status_code=404, detail="Brand not found")
    return brand


@router.get("/", response_model=list[ProductResponse])
def list_products(
    brand_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _get_brand(brand_id, user, db)
    return db.query(Product).filter(Product.brand_id == brand_id).all()


@router.post("/", response_model=ProductResponse, status_code=201)
def create_product(
    brand_id: int,
    data: ProductCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _get_brand(brand_id, user, db)
    product = Product(brand_id=brand_id, **data.model_dump())
    db.add(product)
    db.commit()
    db.refresh(product)
    return product


@router.post("/{product_id}/images", response_model=ProductResponse)
async def upload_product_images(
    brand_id: int,
    product_id: int,
    files: list[UploadFile],
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    _get_brand(brand_id, user, db)
    product = db.query(Product).filter(Product.id == product_id, Product.brand_id == brand_id).first()
    if not product:
        raise HTTPException(status_code=404, detail="Product not found")

    uploaded_urls = []
    for file in files:
        file_bytes = await file.read()
        url = await upload_product_image(file_bytes, file.filename)
        uploaded_urls.append(url)

    product.image_urls = (product.image_urls or []) + uploaded_urls
    db.commit()
    db.refresh(product)
    return product
