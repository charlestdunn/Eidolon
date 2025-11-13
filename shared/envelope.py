from pydantic import BaseModel, Field
from typing import Any, Dict, List, Optional
from datetime import datetime
import uuid

class Envelope(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    timestamp: str = Field(default_factory=lambda: datetime.utcnow().isoformat() + "Z")
    source: str
    corr_id: str
    type: str
    payload: Dict[str, Any] = {}
    labels: Dict[str, Any] = {
        "classification": "U",
        "pii": False,
        "sci": False,
        "need_to_know": []
    }
    sig: Optional[str] = None
