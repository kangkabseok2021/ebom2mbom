from fastapi import FastAPI, HTTPException
from schemas import EBOMItem, MBOMResponse
from transformer import BOMTransformer
from erp_client import ERPClient

app = FastAPI(title="eBOM to mBOM Transformer Middleware")
transformer = BOMTransformer()
erp_client = ERPClient()

@app.get("/")
def read_root():
    return {"message": "BOM Transformation API is running"}

@app.post("/transform", response_model=MBOMResponse)
def transform_bom(ebom: EBOMItem):
    try:
        # 1. Transform (Flatten + Enrich)
        mbom_items = transformer.transform(ebom)
        
        # 2. Push to Mock ERP
        response = erp_client.push_mbom(mbom_items)
        
        return response
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
