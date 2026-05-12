import json
import os
from datetime import datetime
import uuid
from typing import List
from schemas import MBOMItem, MBOMResponse

class ERPClient:
    def __init__(self, db_path: str = "data/erp_db.jsonl"):
        self.db_path = db_path
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)

    def push_mbom(self, items: List[MBOMItem]) -> MBOMResponse:
        """Appends the mBOM to the local JSONL 'database'."""
        mbom_id = f"MBOM-{uuid.uuid4().hex[:8].upper()}"
        timestamp = datetime.now().isoformat()
        
        record = {
            "mbom_id": mbom_id,
            "timestamp": timestamp,
            "items": [item.model_dump() for item in items]
        }
        
        with open(self.db_path, "a") as f:
            f.write(json.dumps(record) + "\n")
            
        return MBOMResponse(
            mbom_id=mbom_id,
            timestamp=timestamp,
            items=items
        )
