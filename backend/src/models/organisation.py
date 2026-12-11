from dataclasses import dataclass
from uuid import UUID


@dataclass
class Organisation:
    id: UUID
    owner_id: UUID
    org_name: str