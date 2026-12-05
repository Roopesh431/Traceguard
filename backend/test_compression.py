
from PIL import Image
from pathlib import Path

test_folder = Path(__file__).parent / "test"
output_folder = test_folder / "transformations"
output_folder.mkdir(parents=True, exist_ok=True)

original = Image.open(test_folder / "test.png").convert("RGB")

# Save as JPEG with reduced quality
original.save(
    output_folder / "compressed.jpg",
    format="JPEG",
    quality=35,
    optimize=True
)

print("Original format: PNG")
print("Compressed format: JPEG")
print("Original dimensions:", original.size)
print("JPEG quality: 35")
print("Compressed image saved successfully!")
