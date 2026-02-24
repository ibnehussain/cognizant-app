from dataclasses import dataclass, field, asdict
from typing import Optional
import uuid


@dataclass
class User:
    email: str
    passwordHash: str
    name: str
    userId: str = field(default_factory=lambda: str(uuid.uuid4()))
    id: str = field(default_factory=lambda: str(uuid.uuid4()))
    role: str = "customer"
    addresses: list = field(default_factory=list)

    def to_dict(self):
        d = asdict(self)
        d["userId"] = self.userId
        return d

    @staticmethod
    def from_dict(data: dict) -> "User":
        return User(
            id=data.get("id", str(uuid.uuid4())),
            userId=data.get("userId", data.get("id")),
            email=data["email"],
            passwordHash=data.get("passwordHash", ""),
            name=data.get("name", ""),
            role=data.get("role", "customer"),
            addresses=data.get("addresses", []),
        )
