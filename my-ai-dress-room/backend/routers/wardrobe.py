from fastapi import APIRouter, HTTPException
from fastapi.responses import Response
import config
from services import drive_service

router = APIRouter(prefix="/api", tags=["wardrobe"])


@router.get("/wardrobe")
def wardrobe():
    return {
        "source": drive_service.mode(),
        "models": drive_service.list_images(config.MODEL_FOLDER),
        "categories": {k: drive_service.list_images(v) for k, v in config.CATEGORIES.items()},
    }


@router.get("/image/{image_id:path}")
def image(image_id: str):
    try:
        data, mime = drive_service.get_image_bytes(image_id)
    except Exception as e:
        raise HTTPException(404, str(e))
    return Response(data, media_type=mime, headers={"Cache-Control": "max-age=3600"})
