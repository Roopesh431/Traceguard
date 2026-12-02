
from pathlib import Path
from app.forensics.feature_matching import compare_with_orb

BASE_DIR = Path(__file__).resolve().parent

image_one = BASE_DIR / "test" / "test.png"
image_two = BASE_DIR / "test" / "testC.png"

# Check whether both files exist
if not image_one.exists() or not image_two.exists():
    print("Image files not found!")
    print("Image 1:", image_one.exists(), image_one)
    print("Image 2:", image_two.exists(), image_two)
else:
    result = compare_with_orb(str(image_one), str(image_two))

    print("\nTRACEGUARD - ORB Comparison")
    print("-" * 35)

    for key, value in result.items():
        print(f"{key}: {value}")
