
from PIL import Image
from pathlib import Path

test_folder = Path(__file__).parent / "test"
output_folder = test_folder / "transformations"
output_folder.mkdir(parents=True, exist_ok=True)

original = Image.open(test_folder / "test.png").convert("RGB")

# Resize to 50% of the original dimensions
resized = original.resize(
    (original.width // 2, original.height // 2),
    Image.Resampling.LANCZOS
)

resized.save(output_folder / "resized.png")

print("Original dimensions:", original.size)
print("Resized dimensions:", resized.size)
print("Resized image saved successfully!")
