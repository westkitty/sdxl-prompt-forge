from typing import List, Optional, Dict
from enum import Enum
from pydantic import BaseModel, Field
import uuid
from datetime import datetime

class Entry(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    text: str
    tags: List[str] = Field(default_factory=list)
    enabled: bool = True
    weight: float = 1.0
    thumbnail: Optional[str] = None # Base64 encoded image

class LoraEntry(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str = "LoRA Name"
    trigger_word: str = ""
    weight: float = 1.0
    enabled: bool = True

class NegativeEntry(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    text: str
    enabled: bool = True

class HistoryEntry(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: datetime = Field(default_factory=datetime.now)
    prompt: str
    negative_prompt: str
    meta: Dict[str, str] = Field(default_factory=dict)


class CategoryType(str, Enum):
    SUBJECT = "subject"
    STYLE = "style"
    ENVIRONMENT = "environment"
    LIGHTING = "lighting"
    CAMERA = "camera"
    MODE_SPECIFIC = "mode_specific" # e.g. for Male Only or Epic Only
    OTHER = "other"

class Category(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: Optional[str] = None
    type: CategoryType = CategoryType.OTHER
    entries: List[Entry] = Field(default_factory=list)
    enabled: bool = True
    order: int = 0

class EnhancementProfile(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: str
    added_categories: List[str] = Field(default_factory=list) # List of category IDs to force append
    suffix_prompt: str = "" # Text to append to the very end

class Preset(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    description: Optional[str] = None
    mode: str = "all" # 'all', 'male', 'epic'
    tags: List[str] = Field(default_factory=list) # Filter tags
    batch_count: int = 1
    base_prompt: str = ""
    negative_prompt: str = "" # No default negative prompt logic
    category_settings: Dict[str, bool] = Field(default_factory=dict) # Map CategoryID -> Enabled for this preset
    enhancement_ids: List[str] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.now)
    updated_at: datetime = Field(default_factory=datetime.now)

class VaultData(BaseModel):
    version: int = 2
    categories: List[Category] = Field(default_factory=list)
    presets: List[Preset] = Field(default_factory=list)
    enhancements: List[EnhancementProfile] = Field(default_factory=list)
    loras: List[LoraEntry] = Field(default_factory=list)
    negatives: List[NegativeEntry] = Field(default_factory=list)
    history: List[HistoryEntry] = Field(default_factory=list)
    wildcard_mappings: Dict[str, str] = Field(default_factory=dict) # Map CategoryID -> Wildcard Filename
    settings: Dict[str, str] = Field(default_factory=dict) # Theme, AutoLock settings

