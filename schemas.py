from __future__ import annotations
from typing import List, Optional
from pydantic import BaseModel, Field

class EBOMItem(BaseModel):
    part_number: str = Field(..., description="Unique identifier for the part")
    description: str = Field(..., description="Textual description of the part")
    quantity: float = Field(..., description="Quantity of this part in the assembly")
    unit: str = Field("PCS", description="Unit of measure (e.g., PCS, g, m)")
    children: List[EBOMItem] = Field(default_factory=list, description="Sub-assemblies or components")

class MBOMItem(BaseModel):
    part_number: str
    description: str
    total_quantity: float
    unit: str
    notes: Optional[str] = None

class MBOMResponse(BaseModel):
    mbom_id: str
    timestamp: str
    items: List[MBOMItem]
