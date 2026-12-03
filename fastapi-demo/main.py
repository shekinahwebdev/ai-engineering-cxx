from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

class ItemInput(BaseModel):
    name: str
    price: float

items: dict[int, dict] = {}

@app.post("/items", status_code=201)
def create_item(item: ItemInput):
    item_id = max(items, default=0) + 1
    items[item_id] = {"id": item_id, **item.model_dump()}
    return items[item_id]

@app.get("/items")
def list_items():
    return list(items.values())

@app.get("/items/{item_id}")
def get_item(item_id: int):
    if item_id not in items:
        raise HTTPException(status_code=404, detail="Item not found")
    return items[item_id]

@app.put("/items/{item_id}")
def update_item(item_id: int, item: ItemInput):
    if item_id not in items:
        raise HTTPException(status_code=404, detail="Item not found")
    items[item_id] = {"id": item_id, **item.model_dump()}
    return items[item_id]

@app.delete("/items/{item_id}")
def delete_item(item_id: int):
    if item_id not in items:
        raise HTTPException(status_code=404, detail="Item not found")
    del items[item_id]
    return {"deleted": True}