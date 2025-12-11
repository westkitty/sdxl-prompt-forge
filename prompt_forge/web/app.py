from fastapi import FastAPI, Request, HTTPException, Body, Depends
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import os
from typing import List, Optional

from ..models import VaultData, Category, Entry
from ..data import load_vault, save_vault
from ..lib import PromptForgeLib

app = FastAPI()

# Locate templates
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEMPLATES_DIR = os.path.join(BASE_DIR, "templates")
if not os.path.exists(TEMPLATES_DIR):
    os.makedirs(TEMPLATES_DIR)

templates = Jinja2Templates(directory=TEMPLATES_DIR)

# Global State
VAULT_FILE = "vault.enc"
STATE = {
    "vault": None,
    "passphrase": None,
    "lib": None
}

class LoginRequest(BaseModel):
    passphrase: str

class GenerateRequest(BaseModel):
    count: int = 1
    mode: str = "all"
    preset_id: Optional[str] = None
    tags: Optional[List[str]] = None


# --- Helpers ---
def check_auth():
    if not STATE["vault"]:
        raise HTTPException(status_code=401, detail="Not logged in")
    return True

def get_lib():
    if not STATE["lib"]:
         raise HTTPException(status_code=401, detail="Not logged in")
    return STATE["lib"]

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request, "logged_in": STATE["vault"] is not None})

@app.post("/api/login")
async def login(req: LoginRequest):
    try:
        vault = load_vault(req.passphrase, VAULT_FILE)
        if not vault:
            # Vault doesn't exist?
            return JSONResponse({"error": "Vault not found. Please init via CLI."}, status_code=404)
        
        STATE["vault"] = vault
        STATE["passphrase"] = req.passphrase
        STATE["lib"] = PromptForgeLib(vault)
        return {"status": "ok"}
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=401)

@app.get("/api/auth_check")
async def auth_check():
    return {"logged_in": STATE["vault"] is not None}

@app.post("/api/generate")
async def generate(req: GenerateRequest):
    if not STATE["lib"]:
        raise HTTPException(status_code=401, detail="Not logged in")
    
    # Reload vault if needed? No, memory state is fine.
    # Pass preset if ID provided
    preset = None
    if req.preset_id:
        preset = next((p for p in STATE["vault"].presets if p.id == req.preset_id), None)
        
    results = STATE["lib"].generate_batch(req.count, preset=preset, required_tags=req.tags)

    return results

@app.get("/api/history")
async def get_history():
    if not STATE["vault"]:
        raise HTTPException(status_code=401, detail="Not logged in")
    return STATE["vault"].history

@app.post("/api/bulk_update_category")
async def bulk_update(data: dict = Body(...)):
    # Expects { category_id: str, text_blob: str }
    if not STATE["lib"]:
        raise HTTPException(status_code=401, detail="Not logged in")
    
    cat_id = data.get("category_id")
    text_blob = data.get("text_blob")
    
    cat = next((c for c in STATE["vault"].categories if c.id == cat_id), None)
    if not cat:
        raise HTTPException(status_code=404, detail="Category not found")
        
    # Simple strategy: clear entries and re-add? Or append?
    # Let's support append vs replace mode. For now: Append unique.
    
    lines = [l.strip() for l in text_blob.split('\n') if l.strip()]
    added = 0
    for line in lines:
        # Check dupe
        if not any(e.text == line for e in cat.entries):
            STATE["lib"].add_entry(cat.id, line)
            added += 1
            
    return {"status": "ok", "added": added}

@app.get("/api/loras")
async def get_loras():
    if not STATE["vault"]: return []
    return STATE["vault"].loras

@app.get("/api/negatives")
async def get_negatives():
    if not STATE["vault"]: return []
    return STATE["vault"].negatives


@app.get("/api/categories")
async def get_categories():
    if not STATE["vault"]:
        raise HTTPException(status_code=401, detail="Not logged in")
    return STATE["vault"].categories

@app.post("/api/save")
async def save_data():
    if not STATE["vault"]:
        raise HTTPException(status_code=401, detail="Not logged in")
    save_vault(STATE["vault"], STATE["passphrase"], VAULT_FILE)
    save_vault(STATE["vault"], STATE["passphrase"], VAULT_FILE)
    return {"status": "saved"}

@app.post("/api/toggle_category")
async def toggle_category(data: dict = Body(...)):
    if not STATE["vault"]:
        raise HTTPException(status_code=401, detail="Not logged in")
    
    cat_id = data.get("category_id")
    cat = next((c for c in STATE["vault"].categories if c.id == cat_id), None)
    if cat:
        cat.enabled = not cat.enabled
        return {"status": "ok", "enabled": cat.enabled}
    return {"status": "error", "detail": "not found"}

# --- Category CRUD ---
class CreateCategoryRequest(BaseModel):
    name: str

class DeleteCategoryRequest(BaseModel):
    id: str

@app.post("/api/categories/create")
def create_category(req: CreateCategoryRequest, user=Depends(check_auth)):
    lib = get_lib()
    cat = lib.create_category(req.name)
    return {"status": "ok", "category": cat}

@app.post("/api/categories/delete")
def delete_category(req: DeleteCategoryRequest, user=Depends(check_auth)):
    lib = get_lib()
    if lib.delete_category(req.id):
        return {"status": "ok"}
    raise HTTPException(404, "Category not found")

# --- Presets CRUD ---
class CreatePresetRequest(BaseModel):
    name: str
    mode: str
    tags: List[str]
    batch_count: int

class DeletePresetRequest(BaseModel):
    id: str

@app.get("/api/presets")
def get_presets(user=Depends(check_auth)):
    lib = get_lib()
    return lib.vault.presets

@app.post("/api/presets/create")
def create_preset(req: CreatePresetRequest, user=Depends(check_auth)):
    lib = get_lib()
    preset = lib.create_preset(req.name, req.mode, req.tags, req.batch_count)
    return {"status": "ok", "preset": preset}

@app.post("/api/presets/delete")
def delete_preset(req: DeletePresetRequest, user=Depends(check_auth)):
    lib = get_lib()
    if lib.delete_preset(req.id):
        return {"status": "ok"}
    raise HTTPException(404, "Preset not found")
