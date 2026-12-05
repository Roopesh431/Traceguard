
from PIL import Image, ImageEnhance
from pathlib import Path

test_folder = Path(__file__).parent / "test"
output_folder = test_folder / "transformations"
output_folder.mkdir(parents=True, exist_ok=True)

original = Image.open(test_folder / "test.png").convert("RGB")

# Increase brightness
edited = ImageEnhance.Brightness(original).enhance(1.5)

# Increase contrast
edited = ImageEnhance.Contrast(edited).enhance(1.3)

edited.save(output_folder / "brightness_contrast.png")

print("Original dimensions:", original.size)
print("Brightness: 1.5x")
print("Contrast: 1.3x")
print("Edited image saved successfully!")
