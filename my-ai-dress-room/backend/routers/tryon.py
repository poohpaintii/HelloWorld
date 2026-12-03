from datetime import datetime
from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel
from services import drive_service, tryon_service
from database.db import log_look

router = APIRouter(prefix="/api", tags=["tryon"])


class Garment(BaseModel):
    id: str
    category: str


class TryOnRequest(BaseModel):
    model_id: str
    garments: list[Garment]


@router.post("/finish-look")
async def finish_look(req: TryOnRequest):
    try:
        person, person_mime = drive_service.get_image_bytes(req.model_id)
        garments = [(*drive_service.get_image_bytes(g.id), g.category) for g in req.garments]
        result = await tryon_service.try_on(person, person_mime, garments)
    except Exception as e:
        log_look(req.model_id, [g.id for g in req.garments], None, "failed")
        raise HTTPException(500, f"Try-on failed: {e}")
    name = f"look_{datetime.now():%Y%m%d_%H%M%S}.png"
    saved = drive_service.save_finish_look(name, result)
    log_look(req.model_id, [g.id for g in req.garments], saved, "ok")
    return Response(result, media_type="image/png", headers={"X-Look-Id": saved})
