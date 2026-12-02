
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from app.forensics.similarity import compare_images

router = APIRouter()


class SimilarityRequest(BaseModel):
    image_one_hash: str
    image_two_hash: str


@router.post("/compare")
def compare(request: SimilarityRequest):

    try:
        result = compare_images(
            request.image_one_hash,
            request.image_two_hash
        )

        return {
            "status": "success",
            "comparison": {
                "algorithm": "pHash",
                "hamming_distance": result["distance"],
                "similarity_percentage": result["similarity_percentage"],
                "interpretation": (
                    "Similarity score only; not proof of common origin"
                )
            }
        }

    except (ValueError, TypeError):
        raise HTTPException(
            status_code=400,
            detail="Invalid perceptual hash"
        )
