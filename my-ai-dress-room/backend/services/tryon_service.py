"""AI Virtual Try-On. Garments are applied one after another onto the model image."""
import base64
import httpx
import config


async def _replicate(person: bytes, garment: bytes, category: str) -> bytes:
    def uri(b: bytes) -> str:
        return "data:image/png;base64," + base64.b64encode(b).decode()
    headers = {"Authorization": f"Bearer {config.REPLICATE_API_TOKEN}", "Prefer": "wait=60"}
    body = {"version": config.REPLICATE_MODEL_VERSION,
            "input": {"human_img": uri(person), "garm_img": uri(garment),
                      "category": "lower_body" if category in ("pants", "skirts") else "upper_body"}}
    async with httpx.AsyncClient(timeout=180) as client:
        r = await client.post("https://api.replicate.com/v1/predictions", json=body, headers=headers)
        r.raise_for_status()
        pred = r.json()
        while pred["status"] not in ("succeeded", "failed", "canceled"):
            r = await client.get(pred["urls"]["get"], headers=headers)
            pred = r.json()
        if pred["status"] != "succeeded":
            raise RuntimeError(pred.get("error") or "try-on failed")
        out = pred["output"]
        url = out[0] if isinstance(out, list) else out
        return (await client.get(url)).content


async def try_on(person: bytes, garments: list[tuple[bytes, str]]) -> bytes:
    """garments: list of (image_bytes, category). Returns final image bytes."""
    if config.TRYON_PROVIDER == "mock":
        return person  # Phase 1: returns model image unchanged
    result = person
    # Shoes/bags/accessories are not supported by most VTON models; apply clothing only.
    for g, cat in garments:
        if cat in ("tops", "pants", "skirts"):
            result = await _replicate(result, g, cat)
    return result
