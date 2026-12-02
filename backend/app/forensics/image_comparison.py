
import hashlib
import numpy as np

from app.forensics.similarity import (
    generate_perceptual_hash,
    compare_all_hashes
)

from app.forensics.feature_matching import compare_with_orb


def calculate_sha256(file_path):
    sha256 = hashlib.sha256()

    with open(file_path, "rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            sha256.update(chunk)

    return sha256.hexdigest()


def make_json_safe(value):
    """Convert NumPy values into JSON-compatible Python values."""

    if isinstance(value, dict):
        return {
            str(key): make_json_safe(item)
            for key, item in value.items()
        }

    if isinstance(value, (list, tuple)):
        return [make_json_safe(item) for item in value]

    if isinstance(value, np.ndarray):
        return value.tolist()

    if isinstance(value, np.generic):
        return value.item()

    return value


def compare_images_full(image_one, image_two):

    hash_one = generate_perceptual_hash(image_one)
    hash_two = generate_perceptual_hash(image_two)

    sha_one = calculate_sha256(image_one)
    sha_two = calculate_sha256(image_two)

    hash_comparison = compare_all_hashes(
        hash_one,
        hash_two
    )

    orb_result = compare_with_orb(
        image_one,
        image_two
    )

    result = {
        "exact_match": sha_one == sha_two,
        "sha256": {
            "image_one": sha_one,
            "image_two": sha_two
        },
        "perceptual_comparison": hash_comparison,
        "orb_comparison": orb_result,
        "interpretation": (
            "Identical files"
            if sha_one == sha_two
            else "Further visual and provenance analysis required"
        )
    }

    return make_json_safe(result)
