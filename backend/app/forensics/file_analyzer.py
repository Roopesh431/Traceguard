
import hashlib
import mimetypes
from pathlib import Path
from PIL import Image, ExifTags
from app.forensics.similarity import generate_perceptual_hash


def calculate_sha256(file_path: str) -> str:
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def extract_image_metadata(file_path: str) -> dict:
    metadata = {}

    try:
        with Image.open(file_path) as image:
            metadata["format"] = image.format
            metadata["width"] = image.width
            metadata["height"] = image.height
            metadata["mode"] = image.mode

            exif_data = image.getexif()

            for tag_id, value in exif_data.items():
                tag_name = ExifTags.TAGS.get(tag_id, str(tag_id))

                if isinstance(value, bytes):
                    continue

                metadata[tag_name] = str(value)

    except Exception:
        metadata["metadata_status"] = "Unable to extract image metadata"

    return metadata



def analyze_file(file_path: str) -> dict:
    path = Path(file_path)

    file_size = path.stat().st_size
    mime_type, _ = mimetypes.guess_type(path.name)

    result = {
        "filename": path.name,
        "file_size_bytes": file_size,
        "file_size_mb": round(file_size / (1024 * 1024), 2),
        "mime_type": mime_type or "unknown",
        "sha256": calculate_sha256(file_path),
        "metadata": {},
        "perceptual_hashes": None
    }

    if mime_type and mime_type.startswith("image/"):
        result["metadata"] = extract_image_metadata(file_path)
        result["perceptual_hashes"] = generate_perceptual_hash(file_path)

    return result

