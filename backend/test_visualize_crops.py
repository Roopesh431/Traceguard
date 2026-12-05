
import os
import cv2

from app.forensics.feature_matching import compare_crop_region

cv2.setRNGSeed(42)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEST_DIR = os.path.join(BASE_DIR, "test")

original_path = os.path.join(TEST_DIR, "test_complex.png")

crop_images = [
    "test_complex_crop1.png",
    "test_complex_crop2.png",
    "test_complex_crop3.png",
    "test_complex_crop4.png",
    "test_complex_crop5.png",
    "test_complex_crop6.png",
]

original = cv2.imread(original_path)

if original is None:
    raise ValueError("Could not load original reference image.")

visualization = original.copy()

for filename in crop_images:
    crop_path = os.path.join(TEST_DIR, filename)

    if not os.path.exists(crop_path):
        print(f"SKIPPED: {filename}")
        continue

    result = compare_crop_region(original_path, crop_path)

    if result.get("status") != "match_found":
        print(f"NO MATCH: {filename}")
        continue

    region = result["matching_region"]

    x = region["x"]
    y = region["y"]
    width = region["width"]
    height = region["height"]

    # Draw the detected crop boundary.
    cv2.rectangle(
        visualization,
        (x, y),
        (x + width, y + height),
        (0, 255, 0),
        2
    )

    # Add crop filename.
    label = filename.replace("test_complex_", "")

    cv2.putText(
        visualization,
        label,
        (x, max(20, y - 8)),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.5,
        (0, 255, 0),
        2
    )

    print(f"\nMATCH: {filename}")
    print(f"Region: x={x}, y={y}, width={width}, height={height}")

# Create evidence directory.
output_dir = os.path.join(
    TEST_DIR,
    "evidence",
    "findings"
)

os.makedirs(output_dir, exist_ok=True)

output_path = os.path.join(
    output_dir,
    "all_crop_localizations.png"
)

success = cv2.imwrite(output_path, visualization)

if not success:
    raise RuntimeError("Could not save visualization.")

print("\nVisualization saved successfully:")
print(output_path)
