from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.deps import get_current_user
from app.models.brand import Brand
from app.models.user import User
from app.schemas.brand import BrandCreate, BrandResponse, BrandUpdate

router = APIRouter(prefix="/brands", tags=["brands"])


@router.get("/", response_model=list[BrandResponse])
def list_brands(user: User = Depends(get_current_user), db: Session = Depends(get_db)):
    return db.query(Brand).filter(Brand.owner_id == user.id).all()


@router.post("/", response_model=BrandResponse, status_code=201)
def create_brand(
    data: BrandCreate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    brand = Brand(owner_id=user.id, **data.model_dump())
    db.add(brand)
    db.commit()
    db.refresh(brand)
    return brand


@router.get("/{brand_id}", response_model=BrandResponse)
def get_brand(
    brand_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    brand = db.query(Brand).filter(Brand.id == brand_id, Brand.owner_id == user.id).first()
    if not brand:
        raise HTTPException(status_code=404, detail="Brand not found")
    return brand


@router.patch("/{brand_id}", response_model=BrandResponse)
def update_brand(
    brand_id: int,
    data: BrandUpdate,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    brand = db.query(Brand).filter(Brand.id == brand_id, Brand.owner_id == user.id).first()
    if not brand:
        raise HTTPException(status_code=404, detail="Brand not found")

    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(brand, key, value)

    db.commit()
    db.refresh(brand)
    return brand


@router.delete("/{brand_id}", status_code=204)
def delete_brand(
    brand_id: int,
    user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    brand = db.query(Brand).filter(Brand.id == brand_id, Brand.owner_id == user.id).first()
    if not brand:
        raise HTTPException(status_code=404, detail="Brand not found")
    db.delete(brand)
    db.commit()
