
import cv2
import os

from app.forensics.feature_matching import compare_crop_region

cv2.setRNGSeed(42)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEST_DIR = os.path.join(BASE_DIR, "test")

original = os.path.join(TEST_DIR, "test_complex.png")

positive_images = [
    "test_complex_crop.png",
    "test_complex_crop1.png",
    "test_complex_crop2.png",
    "test_complex_crop3.png",
    "test_complex_crop4.png",
    "test_complex_crop5.png",
    "test_complex_crop6.png",
    "test_complex_crop_resized_q40.jpg",
    "test_complex_crop_resized_q40_bright.jpg",
]

negative_images = [
    "unrelated_complex.jpg",
    "unrelated_city2.jpg",
    "unrelated_building.jpg",
    "unrelated_jungle.jpg",
]

results = []

print("\n========== TRACEGUARD BENCHMARK ==========\n")

for filename in positive_images + negative_images:

    image_path = os.path.join(TEST_DIR, filename)

    if not os.path.exists(image_path):
        print(f"SKIPPED: {filename} (file not found)")
        continue

    result = compare_crop_region(original, image_path)

    status = result.get("status", "unknown")
    good = result.get("good_matches", 0)
    verified = result.get("verified_matches", 0)
    ratio = result.get("verified_match_ratio", 0)

    expected = "MATCH" if filename in positive_images else "NO MATCH"
    actual = "MATCH" if status == "match_found" else "NO MATCH"

    passed = expected == actual
    results.append(passed)

    print(f"Image: {filename}")
    print(f"Expected: {expected}")
    print(f"Actual: {actual}")
    print(f"Good matches: {good}")
    print(f"Verified matches: {verified}")
    print(f"Verified ratio: {ratio:.2%}")

    # Display matching coordinates for detected images.
    if status == "match_found":
        region = result.get("matching_region", {})

        x = region.get("x")
        y = region.get("y")
        width = region.get("width")
        height = region.get("height")

        print("\nMatching region:")
        print(f"X: {x}")
        print(f"Y: {y}")
        print(f"Width: {width}")
        print(f"Height: {height}")

    else:
        print(f"Rejection reason: {result.get('reason', 'Not available')}")

    print(f"Test result: {'PASS' if passed else 'FAIL'}")
    print("-" * 50)


print("\n========== BENCHMARK SUMMARY ==========")

print(f"Tests run: {len(results)}")
print(f"Passed: {sum(results)}")
print(f"Failed: {len(results) - sum(results)}")

if results:
    accuracy = (sum(results) / len(results)) * 100
    print(f"Classification accuracy: {accuracy:.2f}%")
