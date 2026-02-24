from dataclasses import dataclass, field, asdict
from typing import List, Optional
import uuid


@dataclass
class ProductVariant:
    size: Optional[str] = None
    color: Optional[str] = None
    stock: int = 0


@dataclass
class Product:
    categoryId: str
    name: str
    description: str
    price: float
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    imageUrl: Optional[str] = None
    variants: List[dict] = field(default_factory=list)
    rating: float = 0.0
    reviewCount: int = 0

    def to_dict(self):
        return asdict(self)

    @staticmethod
    def from_dict(data: dict) -> "Product":
        return Product(
            id=data.get("id", str(uuid.uuid4())),
            categoryId=data["categoryId"],
            name=data["name"],
            description=data.get("description", ""),
            price=data["price"],
            imageUrl=data.get("imageUrl"),
            variants=data.get("variants", []),
            rating=data.get("rating", 0.0),
            reviewCount=data.get("reviewCount", 0),
        )
