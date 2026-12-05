# TRACEGUARD --- Image Forensics Test Results

**Project:** TRACEGUARD\
**Test area:** Image similarity and transformation analysis\
**Status:** Initial exploratory benchmark\
**Date recorded:** 5 December 2026

## 1. Objective

Evaluate the current image-comparison pipeline across five cases:
cropping, resizing, JPEG compression, brightness/contrast editing, and
an unrelated image.

The pipeline reports SHA-256 exact-file comparison, pHash/dHash/aHash
perceptual comparisons, and ORB feature matching with RANSAC geometric
verification.

## 2. Test setup

The original reference was `test.png`.

  -------------------------------------------------------------------------------
  File                                        Role
  ------------------------------------------- -----------------------------------
  `test.png`                                  Original reference image

  `testC.png`                                 Cropped version of the original

  `transformations/resized.png`               Resized to 50% of original width
                                              and height

  `transformations/compressed.jpg`            JPEG saved at quality 35

  `transformations/brightness_contrast.png`   Brightness 1.5× and contrast 1.3×

  `u.jpg`                                     Unrelated cat photograph
  -------------------------------------------------------------------------------

All comparisons were executed through `POST /api/compare-images`; each
recorded request returned HTTP `200 OK`.

## 3. Results summary

  -------------------------------------------------------------------------------
  Experiment       SHA-256      pHash      dHash      aHash   ORB good        ORB
                     exact                                     matches   verified
                     match                                                matches
  ------------- ---------- ---------- ---------- ---------- ---------- ----------
  Cropping              No     50.00%     70.31%     87.50%         51         34

  Resizing              No     96.88%     98.44%    100.00%         59         36

  JPEG                  No     96.88%    100.00%    100.00%         74         65
  compression                                                          

  Brightness            No     96.88%    100.00%    100.00%         56         54
  and contrast                                                         

  Unrelated cat         No     43.75%     42.19%     39.06%          0          0
  image                                                                
  -------------------------------------------------------------------------------

## 4. Individual experiment details

### 4.1 Cropping

**Input:** `test.png` vs `testC.png`.

  Metric                                       Result
  --------------------------------- -----------------
  SHA-256 exact match                           False
  pHash distance / similarity         32 / 64; 50.00%
  dHash distance / similarity         19 / 64; 70.31%
  aHash distance / similarity          8 / 64; 87.50%
  ORB keypoints (image one / two)            108 / 80
  ORB good matches                                 51
  ORB verified matches                             34

**Observation:** The perceptual-hash scores varied for this crop. ORB
found 34 geometrically verified matches.

### 4.2 Resizing

**Input:** `test.png` vs `transformations/resized.png`. The second image
was resized to 50% of the original dimensions using Pillow's LANCZOS
resampling.

  Metric                                       Result
  --------------------------------- -----------------
  SHA-256 exact match                           False
  pHash distance / similarity          2 / 64; 96.88%
  dHash distance / similarity          1 / 64; 98.44%
  aHash distance / similarity         0 / 64; 100.00%
  ORB keypoints (image one / two)            108 / 58
  ORB good matches                                 59
  ORB verified matches                             36

**Observation:** All three perceptual hashes produced high similarity
scores for this resized image. ORB also found geometrically verified
matches.

### 4.3 JPEG compression

**Input:** `test.png` vs `transformations/compressed.jpg`. The JPEG was
saved at quality 35 with optimization enabled.

  Metric                                       Result
  --------------------------------- -----------------
  SHA-256 exact match                           False
  pHash distance / similarity          2 / 64; 96.88%
  dHash distance / similarity         0 / 64; 100.00%
  aHash distance / similarity         0 / 64; 100.00%
  ORB keypoints (image one / two)           108 / 111
  ORB good matches                                 74
  ORB verified matches                             65

**Observation:** The perceptual hashes remained highly similar despite
the format and compression change. ORB also produced many verified
matches in this example.

### 4.4 Brightness and contrast

**Input:** `test.png` vs `transformations/brightness_contrast.png`.
Brightness was increased by 1.5× and contrast by 1.3×.

  Metric                                       Result
  --------------------------------- -----------------
  SHA-256 exact match                           False
  pHash distance / similarity          2 / 64; 96.88%
  dHash distance / similarity         0 / 64; 100.00%
  aHash distance / similarity         0 / 64; 100.00%
  ORB keypoints (image one / two)           108 / 103
  ORB good matches                                 56
  ORB verified matches                             54

**Observation:** The tested brightness and contrast adjustments
preserved the perceptual-hash similarity. ORB found 54 verified matches.

### 4.5 Unrelated image

**Input:** `test.png` vs `u.jpg`, an unrelated cat photograph.

  Metric                                       Result
  --------------------------------- -----------------
  SHA-256 exact match                           False
  pHash distance / similarity         36 / 64; 43.75%
  dHash distance / similarity         37 / 64; 42.19%
  aHash distance / similarity         39 / 64; 39.06%
  ORB keypoints (image one / two)           108 / 916
  ORB good matches                                  0
  ORB verified matches                              0

**Observation:** All three perceptual-hash scores were lower than in the
tested transformation cases, and ORB found no good matches. This is one
negative-control example, not proof that all unrelated images will be
rejected.

## 5. ORB verified-match ratios

Calculated as `verified_matches / good_matches × 100`.

  Experiment                  Verified / good matches            Ratio
  ------------------------- ------------------------- ----------------
  Cropping                                    34 / 51           66.67%
  Resizing                                    36 / 59           61.02%
  JPEG compression                            65 / 74           87.84%
  Brightness and contrast                     54 / 56           96.43%
  Unrelated image                               0 / 0   Not applicable

This ratio is the proportion of ratio-test matches retained by geometric
verification. It is not a confidence score or accuracy percentage.

## 6. Interpretation and limitations

These are preliminary observations from one original image, a small
number of transformed versions, and one unrelated image.

-   **SHA-256** identifies byte-for-byte identical files. A changed
    encoding, resize, crop, or edit normally produces a different
    digest. It does not measure visual similarity.
-   **Perceptual hashes** provide compact visual-similarity signals. A
    similarity percentage derived from Hamming distance is not the
    probability that two files share an origin.
-   **ORB matches** indicate local visual feature correspondences.
    RANSAC geometric verification filters matches that do not fit a
    consistent geometric transformation. Verified matches do not prove
    derivation, authorship, or upload history.
-   **A high score is not proof of common origin.** Unrelated images can
    share visual patterns, and transformed versions can score
    differently depending on content and transformation strength.
-   **A low score is not proof of unrelated origin.** Severe crops,
    overlays, rotations, filters, low resolution, and other edits may
    reduce matching signals.
-   The current interpretation,
    `Further visual and provenance analysis required`, is appropriately
    cautious. These tests do not justify a universal similarity
    threshold or an automatic origin claim.

## 7. Next improvements

1.  Build a larger benchmark using multiple source images and multiple
    examples of each transformation.
2.  Include negative controls with varied subjects, textures, colours,
    and compositions.
3.  Test different crop sizes and positions, rotations, overlays,
    watermarks, blur, sharpening, and repeated recompression.
4.  Record dimensions, formats, file sizes, algorithm settings, and test
    environment for reproducibility.
5.  Evaluate false positives and false negatives before selecting
    thresholds.
6.  Consider crop-aware or local-region matching for partial-image
    discovery.
7.  Keep exact-file matching, visual similarity, provenance evidence,
    and uploader identity as separate evidence categories.

## 8. Current milestone

The image-comparison endpoint returned HTTP `200 OK` for all five
recorded experiments and returned SHA-256 comparison, pHash/dHash/aHash
metrics, ORB keypoint and match counts, and a cautious interpretation
message.

**Milestone status:** Initial image-transformation experiments recorded.
Further benchmarking and validation are required before making
reliability or accuracy claims.
