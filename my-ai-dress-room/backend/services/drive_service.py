"""Google Drive access. Falls back to local storage/wardrobe when Drive is not configured."""
from pathlib import Path
import config

IMG_EXT = {".jpg", ".jpeg", ".png", ".webp"}
SCOPES = ["https://www.googleapis.com/auth/drive"]


def _drive():
    if not (config.DRIVE_ROOT_FOLDER_ID and Path(config.GOOGLE_TOKEN_FILE).exists()):
        return None
    from google.oauth2.credentials import Credentials
    from googleapiclient.discovery import build
    creds = Credentials.from_authorized_user_file(config.GOOGLE_TOKEN_FILE, SCOPES)
    return build("drive", "v3", credentials=creds, cache_discovery=False)


def mode() -> str:
    return "drive" if _drive() else "local"


def _subfolder_id(svc, name: str) -> str | None:
    q = (f"'{config.DRIVE_ROOT_FOLDER_ID}' in parents and name='{name}' "
         "and mimeType='application/vnd.google-apps.folder' and trashed=false")
    files = svc.files().list(q=q, fields="files(id)").execute().get("files", [])
    return files[0]["id"] if files else None


def list_images(folder: str) -> list[dict]:
    svc = _drive()
    if svc:
        fid = _subfolder_id(svc, folder)
        if not fid:
            return []
        q = f"'{fid}' in parents and mimeType contains 'image/' and trashed=false"
        files = svc.files().list(q=q, fields="files(id,name)", pageSize=200).execute().get("files", [])
        return [{"id": f"drive:{f['id']}", "name": f["name"]} for f in files]
    d = config.LOCAL_WARDROBE / folder
    if not d.exists():
        d.mkdir(parents=True, exist_ok=True)
    return [{"id": f"local:{folder}/{p.name}", "name": p.name}
            for p in sorted(d.iterdir()) if p.suffix.lower() in IMG_EXT]


def get_image_bytes(image_id: str) -> tuple[bytes, str]:
    kind, ref = image_id.split(":", 1)
    if kind == "drive":
        svc = _drive()
        meta = svc.files().get(fileId=ref, fields="mimeType").execute()
        return svc.files().get_media(fileId=ref).execute(), meta["mimeType"]
    path = (config.LOCAL_WARDROBE / ref).resolve()
    if config.LOCAL_WARDROBE.resolve() not in path.parents:
        raise ValueError("invalid path")
    mime = "image/png" if path.suffix.lower() == ".png" else "image/jpeg"
    return path.read_bytes(), mime


def save_finish_look(name: str, data: bytes) -> str:
    """Store the result in 08_FINISH_LOOK (Drive or local)."""
    svc = _drive()
    if svc:
        from googleapiclient.http import MediaInMemoryUpload
        fid = _subfolder_id(svc, config.FINISH_FOLDER)
        f = svc.files().create(body={"name": name, "parents": [fid]},
                               media_body=MediaInMemoryUpload(data, mimetype="image/png"),
                               fields="id").execute()
        return f"drive:{f['id']}"
    out = config.LOCAL_WARDROBE / config.FINISH_FOLDER / name
    out.write_bytes(data)
    return f"local:{config.FINISH_FOLDER}/{name}"
