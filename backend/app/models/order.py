from dataclasses import dataclass, field, asdict
from typing import List
from datetime import datetime
import uuid


@dataclass
class Order:
    userId: str
    items: List[dict]
    totalAmount: float
    shippingAddress: dict
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    orderId: str = field(default_factory=lambda: str(uuid.uuid4()))
    status: str = "pending"
    paymentIntentId: str = ""
    createdAt: str = field(default_factory=lambda: datetime.utcnow().isoformat())

    def to_dict(self):
        return asdict(self)

    @staticmethod
    def from_dict(data: dict) -> "Order":
        return Order(
            id=data.get("id", str(uuid.uuid4())),
            orderId=data.get("orderId", str(uuid.uuid4())),
            userId=data["userId"],
            items=data["items"],
            totalAmount=data["totalAmount"],
            shippingAddress=data.get("shippingAddress", {}),
            status=data.get("status", "pending"),
            paymentIntentId=data.get("paymentIntentId", ""),
            createdAt=data.get("createdAt", datetime.utcnow().isoformat()),
        )
