from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.schemas.context import ContextState, DeviceType, MorphRequest, UrgencyLevel
from app.schemas.manifest import UIManifest
from app.services.intent_engine import classify_intent
from app.services.manifest_builder import build_default_manifest, build_morphed_manifest

router = APIRouter(prefix="/api/morph", tags=["morph"])


@router.get("/default", response_model=UIManifest)
def get_default_manifest(
    device: DeviceType = "desktop",
    urgency: UrgencyLevel = "normal",
    accessibility: bool = False,
):
    ctx = ContextState(device=device, urgency=urgency, accessibility=accessibility)
    return build_default_manifest(ctx)


@router.post("", response_model=UIManifest)
async def morph_interface(request: MorphRequest, db: Session = Depends(get_db)):
    intent_result = await classify_intent(request.prompt, request.context)
    if intent_result.intent == "out_of_scope":
        manifest = build_default_manifest(request.context)
        manifest.source = intent_result.source
        manifest.confidence = intent_result.confidence
        manifest.explanation = (
            f"Unsupported prompt: {intent_result.reasoning} "
            "Try a FinTech operations goal such as failed UPI transactions, gateway outages, CFO settlements, refunds, or fraud alerts."
        )
        return manifest
    return build_morphed_manifest(db, intent_result, request.context)


@router.get("/scenarios")
def list_demo_scenarios():
    return [
        {
            "id": "investigation",
            "label": "Investigate Failed Transactions",
            "prompt": "Investigate today's failed transactions",
            "context": {"device": "desktop", "urgency": "normal", "accessibility": False},
        },
        {
            "id": "emergency",
            "label": "UPI Timeout Spike (Emergency)",
            "prompt": "UPI gateway timeout spike",
            "context": {"device": "mobile", "urgency": "high", "accessibility": False},
        },
        {
            "id": "executive",
            "label": "CFO Daily Settlement Summary",
            "prompt": "Prepare CFO daily settlement summary",
            "context": {"device": "desktop", "urgency": "low", "accessibility": False},
        },
        {
            "id": "accessible",
            "label": "Accessible Refund Processing",
            "prompt": "Process pending customer refunds",
            "context": {"device": "desktop", "urgency": "normal", "accessibility": True},
        },
    ]