
import imagehash
from PIL import Image


def generate_perceptual_hash(file_path: str) -> dict:
    with Image.open(file_path) as image:
        return {
            "phash": str(imagehash.phash(image)),
            "dhash": str(imagehash.dhash(image)),
            "ahash": str(imagehash.average_hash(image))
        }


def compare_images(hash_one: str, hash_two: str) -> dict:
    first = imagehash.hex_to_hash(hash_one)
    second = imagehash.hex_to_hash(hash_two)

    distance = first - second
    total_bits = first.hash.size

    return {
        "distance": distance,
        "total_bits": total_bits,
        "similarity_percentage": round(
            (1 - distance / total_bits) * 100, 2
        )
    }


def compare_all_hashes(first: dict, second: dict) -> dict:
    results = {}

    for algorithm in ["phash", "dhash", "ahash"]:
        results[algorithm] = compare_images(
            first[algorithm],
            second[algorithm]
        )

    return results
