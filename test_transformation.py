import pytest
from fastapi.testclient import TestClient
from main import app
from schemas import EBOMItem
from transformer import BOMTransformer
import os
import json

client = TestClient(app)

@pytest.fixture
def sample_ebom():
    return EBOMItem(
        part_number="ASSY-DRONE-01",
        description="Quadcopter Assembly",
        quantity=1,
        children=[
            EBOMItem(
                part_number="ASSY-FRAME-01",
                description="Carbon Frame",
                quantity=1,
                children=[
                    EBOMItem(
                        part_number="SCR-M3-10",
                        description="M3x10 Steel Screw",
                        quantity=8
                    ),
                    EBOMItem(
                        part_number="NUT-M3",
                        description="M3 Nylon Nut",
                        quantity=8
                    )
                ]
            ),
            EBOMItem(
                part_number="ASSY-POWER-01",
                description="Power System",
                quantity=1,
                children=[
                    EBOMItem(
                        part_number="MOT-2212",
                        description="Brushless Motor",
                        quantity=4
                    ),
                    EBOMItem(
                        part_number="SCR-M3-10",
                        description="M3x10 Steel Screw",
                        quantity=16
                    )
                ]
            )
        ]
    )

def test_flattening(sample_ebom):
    transformer = BOMTransformer()
    mbom = transformer.transform(sample_ebom)
    
    # SCR-M3-10 appears in two places: 8 in frame, 16 in power. Total = 24.
    # But wait, it's a consumable, so 24 * 1.1 = 26.4
    scr_item = next(item for item in mbom if item.part_number == "SCR-M3-10")
    assert scr_item.total_quantity == pytest.approx(26.4)
    assert "[Applied 10% Waste Factor]" in scr_item.notes

def test_enrichment_rules(sample_ebom):
    transformer = BOMTransformer()
    mbom = transformer.transform(sample_ebom)
    
    # Check for Loctite (999-01)
    # It should be added for ASSY-DRONE-01, ASSY-FRAME-01, and ASSY-POWER-01
    # Each ASSY- adds 5g. Total 3 assemblies * 5g = 15g.
    # BUT Loctite is ALSO a consumable (in my transformer list), so 15g * 1.1 = 16.5g?
    # Wait, in transformer.py I add Loctite *after* calculating consumables for the original list?
    # Let's check transformer.py logic:
    # 1. Flatten
    # 2. Loop through flat_bom
    #    - If consumable (keyword or ID), multiply by 1.1
    #    - If ASSY-, create NEW items (Loctite, Boxes)
    #    - Merge NEW items back.
    # So the added Loctite is NOT multiplied by 1.1 in the SAME loop iteration.
    # HOWEVER, if I have 3 ASSY- parts, I add Loctite 3 times.
    
    loctite_item = next(item for item in mbom if item.part_number == "999-01")
    assert loctite_item.total_quantity == 15.0 # 3 assemblies * 5g
    
    # Check for Boxes
    # BOX-01: 3 assemblies * 1 = 3
    # BOX-001: 3 assemblies * 1 = 3
    box01 = next(item for item in mbom if item.part_number == "BOX-01")
    assert box01.total_quantity == 3.0
    
    box001 = next(item for item in mbom if item.part_number == "BOX-001")
    assert box001.total_quantity == 3.0

def test_api_transform(sample_ebom):
    # Ensure data dir is clean for test
    db_file = "data/erp_db.jsonl"
    if os.path.exists(db_file):
        os.remove(db_file)
        
    response = client.post("/transform", json=sample_ebom.model_dump())
    assert response.status_code == 200
    data = response.json()
    assert "mbom_id" in data
    assert len(data["items"]) > 0
    
    # Verify file was written
    assert os.path.exists(db_file)
    with open(db_file, "r") as f:
        lines = f.readlines()
        assert len(lines) == 1
        record = json.loads(lines[0])
        assert record["mbom_id"] == data["mbom_id"]
