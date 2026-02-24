from dataclasses import dataclass, field, asdict
from typing import Optional
import uuid


@dataclass
class CartItem:
    userId: str
    productId: str
    name: str
    price: float
    quantity: int
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    imageUrl: Optional[str] = None

    def to_dict(self):
        d = asdict(self)
        d["id"] = f"{self.userId}_{self.productId}"
        return d

    @staticmethod
    def from_dict(data: dict, user_id: str) -> "CartItem":
        return CartItem(
            id=data.get("id", f"{user_id}_{data['productId']}"),
            userId=user_id,
            productId=data["productId"],
            name=data["name"],
            price=data["price"],
            quantity=data["quantity"],
            imageUrl=data.get("imageUrl"),
        )
