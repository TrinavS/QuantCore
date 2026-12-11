from dataclasses import dataclass
from uuid import UUID


@dataclass
class User:
    id: UUID
    email: str
    password_hash: str
    role_id: int
    organisation_id: UUID