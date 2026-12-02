
from fastapi import APIRouter, UploadFile, File, HTTPException
from pathlib import Path
from PIL import Image
from tempfile import TemporaryDirectory

from app.forensics.image_comparison import compare_images_full

router = APIRouter()


def save_and_validate(upload, destination):
    size = 0

    with destination.open("wb") as buffer:
        while chunk := upload.file.read(1024 * 1024):
            size += len(chunk)

            if size > 15 * 1024 * 1024:
                raise HTTPException(
                    status_code=413,
                    detail="Each image must be below 15 MB"
                )

            buffer.write(chunk)

    try:
        with Image.open(destination) as image:
            image.verify()
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Invalid image file"
        )


@router.post("/compare-images")
def compare_uploaded_images(
    image_one: UploadFile = File(...),
    image_two: UploadFile = File(...)
):
    try:
        with TemporaryDirectory() as temp_dir:
            first_path = Path(temp_dir) / "first.img"
            second_path = Path(temp_dir) / "second.img"

            save_and_validate(image_one, first_path)
            save_and_validate(image_two, second_path)

            result = compare_images_full(
                str(first_path),
                str(second_path)
            )

            return {
                "status": "success",
                "message": "Image comparison completed",
                "comparison": result
            }

    finally:
        image_one.file.close()
        image_two.file.close()
