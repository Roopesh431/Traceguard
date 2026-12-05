# TRACEGUARD — Image Forensics Test Results

**Project:** TRACEGUARD  
**Test area:** Image similarity, crop localization, and transformation robustness  
**Status:** Exploratory benchmark; further validation required  
**Last updated:** 5 December 2026

## 1. Objective

Evaluate TRACEGUARD's image-comparison and crop-localization capabilities across:

- SHA-256 exact-file comparison.
- Perceptual hashing (pHash, dHash, aHash).
- ORB feature matching and RANSAC geometric verification.
- Image cropping and resizing.
- JPEG compression.
- Brightness and contrast changes.
- Unrelated-image negative controls.
- Crop localization in a visually complex scene.
- Boundary validation and localization visualization.

The purpose is to investigate whether TRACEGUARD can identify visual correspondences between an original image and modified or cropped versions.

These experiments do not establish authorship, original upload time, or uploader identity.

## 2. Test setup

### 2.1 Initial image-comparison benchmark

The initial benchmark used `test.png` as the reference.

| File | Role |
|---|---|
| `test.png` | Original reference image |
| `testC.png` | Cropped version |
| `transformations/resized.png` | Resized to 50% |
| `transformations/compressed.jpg` | JPEG quality 35 |
| `transformations/brightness_contrast.png` | Brightness 1.5× and contrast 1.3× |
| `u.jpg` | Unrelated cat photograph |

These experiments were executed through `POST /api/compare-images`. The recorded requests returned HTTP 200.

### 2.2 Complex-scene crop-localization benchmark

A detailed generated Hyderabad/Charminar market scene was used as the reference image.

Reference:

`test/test_complex.png`

Positive crop images:

- `test_complex_crop.png`
- `test_complex_crop1.png`
- `test_complex_crop2.png`
- `test_complex_crop3.png`
- `test_complex_crop4.png`
- `test_complex_crop5.png`
- `test_complex_crop6.png`
- `test_complex_crop_resized_q40.jpg`
- `test_complex_crop_resized_q40_bright.jpg`

Negative controls:

- `unrelated_complex.jpg`
- `unrelated_city2.jpg`
- `unrelated_building.jpg`
- `unrelated_jungle.jpg`

The crop-localization tests use:

`compare_crop_region(original_path, cropped_path)`

The function reports ORB good matches, RANSAC-verified matches, match ratio, crop coverage, projected area ratio, and the estimated matching region.

## 3. Initial image-comparison benchmark results

| Experiment | SHA-256 exact match | pHash | dHash | aHash | ORB good matches | ORB verified matches |
|---|---:|---:|---:|---:|---:|---:|
| Cropping | No | 50.00% | 70.31% | 87.50% | 51 | 34 |
| Resizing | No | 96.88% | 98.44% | 100.00% | 59 | 36 |
| JPEG compression | No | 96.88% | 100.00% | 100.00% | 74 | 65 |
| Brightness and contrast | No | 96.88% | 100.00% | 100.00% | 56 | 54 |
| Unrelated cat image | No | 43.75% | 42.19% | 39.06% | 0 | 0 |

### 3.1 Observations

- SHA-256 correctly distinguishes byte-identical files from modified files.
- Perceptual hashes retained high similarity in the tested resizing, compression, and brightness/contrast examples.
- ORB found geometrically verified feature correspondences in the tested transformation cases.
- The unrelated cat image produced no good ORB matches.

These observations apply only to the tested examples.

## 4. Complex-scene crop-localization benchmark

### 4.1 Initial crop experiments

| Experiment | Good matches | Verified matches | Verified ratio | Detected region (x, y, width, height) |
|---|---:|---:|---:|---|
| Original crop | 539 | 520 | 96.47% | (331, 55, 592, 455) |
| Resize + JPEG Q40 | 252 | 217 | 86.11% | (331, 55, 594, 455) |
| Brightness + contrast | 213 | 173 | 81.22% | (330, 51, 595, 458) |

### 4.2 Additional genuine crop experiments

Six additional crops were tested against the same original reference image.

| Image | Good matches | Verified matches | Verified ratio | Detected region (x, y, width, height) |
|---|---:|---:|---:|---|
| Crop 1 | 160 | 147 | 91.87% | (132, 89, 315, 307) |
| Crop 2 | 150 | 143 | 95.33% | (817, 30, 433, 284) |
| Crop 3 | 190 | 182 | 95.79% | (652, 259, 304, 229) |
| Crop 4 | 111 | 100 | 90.09% | (250, 241, 358, 211) |
| Crop 5 | 82 | 79 | 96.34% | (1035, 235, 245, 227) |
| Crop 6 | 305 | 293 | 96.07% | (504, 82, 285, 521) |

The detected dimensions are close to the supplied crop dimensions. Small differences are expected from feature-based geometric estimation and bounding-rectangle rounding.

### 4.3 Crop 5 boundary-validation investigation

The first benchmark run rejected `test_complex_crop5.png`, even though it produced:

- Good matches: 82
- Verified matches: 79
- Verified ratio: 96.34%
- Crop coverage: 10.03%
- Projected area ratio: 98.48%

The rejection reason was:

`Projected region lies outside the original image`

The investigation identified the projected-region boundary validation as the reason for rejection.

A provisional boundary tolerance was introduced:

`BOUNDARY_TOLERANCE_RATIO = 0.03`

The implementation allows small projected-boundary estimation errors, rejects projections that exceed the configured tolerance, and clips accepted coordinates to the original image boundaries.

After this change, crop 5 was accepted and localized at:

`x=1035, y=235, width=245, height=227`

**Important:** The 3% tolerance is experimental. It has not been calibrated against a sufficiently large dataset. It must remain under evaluation, particularly against difficult negative controls.

## 5. Negative-control experiments

Four unrelated images were compared against `test_complex.png`.

| Negative control | Good matches | Verified matches | Verified ratio | Result |
|---|---:|---:|---:|---|
| unrelated_complex.jpg | 12 | 5 | 41.67% | Rejected |
| unrelated_city2.jpg | 6 | 4 | 66.67% | Rejected |
| unrelated_building.jpg | 10 | 4 | 40.00% | Rejected |
| unrelated_jungle.jpg | 12 | 4 | 33.33% | Rejected |

All four were rejected with:

`Too few verified matches`

This demonstrates why verified-match count matters alongside the verified-match ratio.

For example, `unrelated_city2.jpg` had a ratio of 66.67%, but only four verified matches. A high ratio alone is not sufficient evidence of a visual match.

The four negative controls are still a small sample. They do not establish a general false-positive rate.

## 6. Expanded benchmark results

The complete benchmark contains nine positive examples and four negative controls.

| Category | Tests | Passed | Failed |
|---|---:|---:|---:|
| Genuine crop detection | 9 | 9 | 0 |
| Unrelated-image rejection | 4 | 4 | 0 |
| **Overall** | **13** | **13** | **0** |

**Observed classification accuracy on this test set: 100%.**

This figure describes only the 13 examples in this benchmark. It must not be presented as TRACEGUARD's real-world accuracy.

### 6.1 Positive examples

All nine genuine crop examples were classified as `match_found`:

1. Original complex crop.
2. Additional crop 1.
3. Additional crop 2.
4. Additional crop 3.
5. Additional crop 4.
6. Additional crop 5.
7. Additional crop 6.
8. Resized and JPEG-compressed crop.
9. Brightness- and contrast-adjusted crop.

### 6.2 Negative examples

All four unrelated images were classified as `no_match_found`.

This is an encouraging preliminary result, but more varied negative controls are necessary.

## 7. Visual localization verification

A combined localization visualization was generated:

`test/evidence/findings/all_crop_localizations.png`

The visualization contains the six additional crop-localization rectangles drawn over the original reference image.

The rectangles were visually inspected.

Observations:

- All six rectangles appear in their expected image regions.
- Their dimensions are consistent with the supplied crop dimensions.
- Some rectangles overlap because the supplied crops cover overlapping portions of the reference image.
- No obvious major localization errors were observed in the displayed visualization.

This provides visual evidence for the tested localization examples, not proof of general localization accuracy.

## 8. Current experimental validation criteria

The current crop-localization implementation uses these provisional criteria:

| Criterion | Current setting |
|---|---:|
| Minimum verified matches | 12 |
| Minimum verified-match ratio | 0.50 |
| Minimum crop coverage | 0.01 |
| Minimum projected area ratio | 0.10 |
| Boundary tolerance ratio | 0.03 |
| ORB feature count | 2500 |
| Lowe ratio-test threshold | 0.75 |
| RANSAC reprojection threshold | 5.0 |

These are experimental values based on the current tests. They are not universal thresholds and should not be treated as production-calibrated settings.

## 9. Interpretation and limitations

- **SHA-256** identifies byte-for-byte identical files. It does not measure visual similarity.
- **Perceptual hashes** provide compact visual-similarity signals. A percentage derived from Hamming distance is not the probability that two files share an origin.
- **ORB matches** indicate local visual feature correspondences. They do not establish authorship, derivation, or upload history.
- **RANSAC geometric verification** filters feature matches that do not fit a consistent geometric transformation.
- A high verified-match ratio with very few verified matches is insufficient evidence on its own.
- A high match score does not prove common origin. Unrelated images can share visual patterns.
- A low match score does not prove unrelated origin. Severe crops, overlays, rotations, filters, blur, and low resolution can reduce matching signals.
- The current benchmark uses one complex-scene reference image for the crop-localization experiments. It does not yet test generalization across multiple original scenes.
- The four negative controls are insufficient to establish a reliable false-positive rate.
- The detected bounding rectangle is an approximation of the projected crop region. It does not describe every pixel of the source image.
- The current experiments do not identify an original uploader or determine the earliest public appearance of an image.

## 10. Next improvements

1. Build a benchmark using multiple unrelated original reference images.
2. Generate genuine crops from different source images.
3. Add difficult negative controls with similar architecture, colours, textures, and compositions.
4. Test rotations, overlays, watermarks, blur, sharpening, and repeated recompression.
5. Record image dimensions, formats, file sizes, algorithm settings, and test environment.
6. Evaluate false positives and false negatives before selecting thresholds.
7. Inspect projected polygons and geometric transformations in addition to axis-aligned bounding rectangles.
8. Test boundary tolerance against more positive and negative examples.
9. Keep exact-file matching, visual similarity, provenance evidence, earliest discovered public appearance, and uploader identity as separate evidence categories.

## 11. Current milestone

Completed:

- SHA-256 exact-file comparison.
- pHash, dHash, and aHash comparison.
- ORB feature matching.
- RANSAC geometric verification.
- Crop-region localization.
- Provisional geometric and boundary validation.
- Initial image-transformation experiments.
- Expanded 13-case crop-localization benchmark.
- Combined six-crop localization visualization.

**Milestone status:** Preliminary image-forensics and crop-localization experiments documented. The current benchmark passed all 13 test cases. Broader testing across multiple original images and more challenging negative controls remains necessary before making reliability or accuracy claims.
