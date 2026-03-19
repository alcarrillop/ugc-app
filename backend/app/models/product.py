import json
from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class Product(Base):
    __tablename__ = "products"

    id: Mapped[int] = mapped_column(primary_key=True)
    brand_id: Mapped[int] = mapped_column(ForeignKey("brands.id"))
    name: Mapped[str] = mapped_column(String(255))
    description: Mapped[str | None] = mapped_column(Text)
    category: Mapped[str | None] = mapped_column(String(100))
    key_features: Mapped[str | None] = mapped_column(Text)
    _image_urls: Mapped[str | None] = mapped_column("image_urls", Text)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc)
    )

    brand = relationship("Brand", back_populates="products")

    @property
    def image_urls(self) -> list[str] | None:
        if self._image_urls is None:
            return None
        return json.loads(self._image_urls)

    @image_urls.setter
    def image_urls(self, value: list[str] | None):
        self._image_urls = json.dumps(value) if value else None
