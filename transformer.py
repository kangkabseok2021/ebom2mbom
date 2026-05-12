from typing import List, Dict
from schemas import EBOMItem, MBOMItem

class BOMTransformer:
    def __init__(self):
        self.consumable_keywords = ["screw", "bolt", "washer", "nut"]
        self.consumable_ids = ["999-01"] # Loctite is also a consumable

    def transform(self, ebom: EBOMItem) -> List[MBOMItem]:
        """Flattens and enriches the eBOM."""
        # 1. Flatten
        flat_dict: Dict[str, MBOMItem] = {}
        self._flatten(ebom, 1.0, flat_dict)
        
        # 2. Apply rules
        enriched_bom = self._apply_manufacturing_rules(flat_dict)
        
        return list(enriched_bom.values())

    def _flatten(self, item: EBOMItem, multiplier: float, flat_dict: Dict[str, MBOMItem]):
        """Recursively flattens the eBOM into a dictionary keyed by part_number."""
        current_total_qty = item.quantity * multiplier
        
        if item.part_number in flat_dict:
            flat_dict[item.part_number].total_quantity += current_total_qty
        else:
            flat_dict[item.part_number] = MBOMItem(
                part_number=item.part_number,
                description=item.description,
                total_quantity=current_total_qty,
                unit=item.unit,
                notes=None
            )
            
        for child in item.children:
            self._flatten(child, current_total_qty, flat_dict)
            
    def _apply_manufacturing_rules(self, flat_bom: Dict[str, MBOMItem]) -> Dict[str, MBOMItem]:
        """Applies enrichment rules to the flat BOM."""
        new_items: List[MBOMItem] = []
        
        for part_number, item in flat_bom.items():
            # Rule 1: Consumables waste factor (10%)
            is_consumable = any(kw in item.description.lower() for kw in self.consumable_keywords) or \
                           part_number in self.consumable_ids
            
            if is_consumable:
                item.total_quantity *= 1.1
                item.notes = (item.notes or "") + " [Applied 10% Waste Factor]"

            # Rule 2: ASSY- enrichment
            if part_number.startswith("ASSY-"):
                # Add Loctite 242 (Part #999-01) - 5g per assembly
                loctite = MBOMItem(
                    part_number="999-01",
                    description="Loctite 242",
                    total_quantity=5.0 * item.total_quantity,
                    unit="g",
                    notes=f"Added for {part_number}"
                )
                new_items.append(loctite)
                
                # Add Shipping Box (Part #BOX-01) - 1x per assembly
                box = MBOMItem(
                    part_number="BOX-01",
                    description="Shipping Box",
                    total_quantity=1.0 * item.total_quantity,
                    unit="PCS",
                    notes=f"Added for {part_number}"
                )
                new_items.append(box)

                # Rule 3: General Assembly Packaging
                box_extra = MBOMItem(
                    part_number="BOX-001",
                    description="Packaging Box",
                    total_quantity=1.0 * item.total_quantity,
                    unit="PCS",
                    notes=f"Added for {part_number}"
                )
                new_items.append(box_extra)

        # Merge new items into flat_bom
        for new_item in new_items:
            if new_item.part_number in flat_bom:
                flat_bom[new_item.part_number].total_quantity += new_item.total_quantity
                # Update notes if needed, but for enrichment parts it might be redundant
                note_suffix = f" | {new_item.notes}" if new_item.notes else ""
                if note_suffix not in (flat_bom[new_item.part_number].notes or ""):
                    flat_bom[new_item.part_number].notes = (flat_bom[new_item.part_number].notes or "") + note_suffix
            else:
                flat_bom[new_item.part_number] = new_item
                
        return flat_bom
