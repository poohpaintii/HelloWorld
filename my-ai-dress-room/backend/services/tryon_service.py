"""AI Virtual Try-On.

garments: list of (image_bytes, mime_type, category).
- gemini:    sends the model photo + every item in one request (supports shoes/bags/accessories).
- replicate: IDM-VTON, applies clothing one piece at a time.
- mock:      returns the model photo unchanged.
"""
import base64
import httpx
import config

LABELS = {"dresses": "dress", "tops": "top", "pants": "pants", "skirts": "skirt",
          "shoes": "shoes", "bags": "bag", "accessories": "accessory"}

PROMPT = """You are a virtual try-on system.
Image 1 is a full-body photo of a real person. The following images are clothing items: {items}.
Generate ONE photorealistic full-body image of the SAME person from image 1 wearing ALL of these items.
Strict rules:
- Keep the person's face, identity, hairstyle, skin tone, body shape, pose and the background exactly as in image 1.
- Reproduce each item's color, pattern, fabric and details faithfully; fit them naturally to the body.
- Remove/replace any original clothing that the new items cover.
- Full body visible, same framing and aspect ratio as image 1. Output only the image."""


def _b64(b: bytes) -> str:
    return base64.b64encode(b).decode()


async def _gemini(person: bytes, person_mime: str, garments) -> bytes:
    items = ", ".join(f"image {i + 2} = {LABELS.get(c, c)}" for i, (_, _, c) in enumerate(garments))
    parts = [{"text": PROMPT.format(items=items)},
             {"inline_data": {"mime_type": person_mime, "data": _b64(person)}}]
    parts += [{"inline_data": {"mime_type": m, "data": _b64(g)}} for g, m, _ in garments]
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{config.GEMINI_MODEL}:generateContent"
    body = {"contents": [{"parts": parts}],
            "generationConfig": {"responseModalities": ["TEXT", "IMAGE"]}}
    async with httpx.AsyncClient(timeout=180) as client:
        r = await client.post(url, json=body, headers={"x-goog-api-key": config.GEMINI_API_KEY})
    if r.status_code != 200:
        raise RuntimeError(f"Gemini {r.status_code}: {r.text[:300]}")
    data = r.json()
    for cand in data.get("candidates", []):
        for p in cand.get("content", {}).get("parts", []):
            img = p.get("inlineData") or p.get("inline_data")
            if img:
                return base64.b64decode(img["data"])
    reason = data.get("promptFeedback") or data.get("candidates", [{}])[0].get("finishReason")
    raise RuntimeError(f"Gemini ไม่ได้ส่งภาพกลับมา ({reason})")


async def _replicate(person: bytes, garment: bytes, category: str) -> bytes:
    def uri(b: bytes) -> str:
        return "data:image/png;base64," + _b64(b)
    headers = {"Authorization": f"Bearer {config.REPLICATE_API_TOKEN}", "Prefer": "wait=60"}
    cat = {"pants": "lower_body", "skirts": "lower_body", "dresses": "dresses"}.get(category, "upper_body")
    body = {"version": config.REPLICATE_MODEL_VERSION,
            "input": {"human_img": uri(person), "garm_img": uri(garment), "category": cat}}
    async with httpx.AsyncClient(timeout=180) as client:
        r = await client.post("https://api.replicate.com/v1/predictions", json=body, headers=headers)
        r.raise_for_status()
        pred = r.json()
        while pred["status"] not in ("succeeded", "failed", "canceled"):
            pred = (await client.get(pred["urls"]["get"], headers=headers)).json()
        if pred["status"] != "succeeded":
            raise RuntimeError(pred.get("error") or "try-on failed")
        out = pred["output"]
        return (await client.get(out[0] if isinstance(out, list) else out)).content


async def try_on(person: bytes, person_mime: str, garments) -> bytes:
    if config.TRYON_PROVIDER == "gemini":
        return await _gemini(person, person_mime, garments)
    if config.TRYON_PROVIDER == "replicate":
        result = person
        for g, _, cat in garments:
            if cat in ("tops", "pants", "skirts", "dresses"):
                result = await _replicate(result, g, cat)
        return result
    return person
