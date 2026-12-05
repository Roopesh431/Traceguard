
import cv2
import numpy as np


def read_image(image_path):
    image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)

    if image is None:
        raise ValueError(f"Unable to read image: {image_path}")

    return image


def compare_with_orb(image_one: str, image_two: str) -> dict:
    img1 = read_image(image_one)
    img2 = read_image(image_two)

    orb = cv2.ORB_create(nfeatures=1500)

    kp1, des1 = orb.detectAndCompute(img1, None)
    kp2, des2 = orb.detectAndCompute(img2, None)

    if des1 is None or des2 is None:
        return {
            "status": "insufficient_features",
            "keypoints_image_one": int(len(kp1)),
            "keypoints_image_two": int(len(kp2)),
            "good_matches": 0,
            "verified_matches": 0
        }

    matcher = cv2.BFMatcher(cv2.NORM_HAMMING)
    pairs = matcher.knnMatch(des1, des2, k=2)

    good_matches = [
        first for pair in pairs
        if len(pair) == 2
        for first, second in [pair]
        if first.distance < 0.75 * second.distance
    ]

    verified_matches = 0

    if len(good_matches) >= 4:
        points_one = np.float32([
            kp1[m.queryIdx].pt for m in good_matches
        ])

        points_two = np.float32([
            kp2[m.trainIdx].pt for m in good_matches
        ])

        matrix, mask = cv2.findHomography(
            points_one,
            points_two,
            cv2.RANSAC,
            5.0
        )

        if matrix is not None and mask is not None:
            verified_matches = int(mask.sum())

    return {
        "status": "analysis_complete",
        "keypoints_image_one": int(len(kp1)),
        "keypoints_image_two": int(len(kp2)),
        "good_matches": int(len(good_matches)),
        "verified_matches": int(verified_matches)
    }


def compare_crop_region(
    original_path: str,
    cropped_path: str
) -> dict:

    original = read_image(original_path)
    cropped = read_image(cropped_path)

    orb = cv2.ORB_create(nfeatures=2500)

    kp_original, des_original = orb.detectAndCompute(
        original, None
    )

    kp_cropped, des_cropped = orb.detectAndCompute(
        cropped, None
    )

    if des_original is None or des_cropped is None:
        return {
            "status": "insufficient_features",
            "good_matches": 0,
            "verified_matches": 0,
            "matching_region": None
        }

    matcher = cv2.BFMatcher(cv2.NORM_HAMMING)

    pairs = matcher.knnMatch(
        des_cropped,
        des_original,
        k=2
    )

    good_matches = [
        first for pair in pairs
        if len(pair) == 2
        for first, second in [pair]
        if first.distance < 0.75 * second.distance
    ]

    good_count = len(good_matches)

    if good_count < 4:
        return {
            "status": "no_match_found",
            "reason": "Too few good matches",
            "good_matches": int(good_count),
            "verified_matches": 0,
            "matching_region": None
        }

    points_cropped = np.float32([
        kp_cropped[m.queryIdx].pt
        for m in good_matches
    ]).reshape(-1, 1, 2)

    points_original = np.float32([
        kp_original[m.trainIdx].pt
        for m in good_matches
    ]).reshape(-1, 1, 2)

    matrix, mask = cv2.findHomography(
        points_cropped,
        points_original,
        cv2.RANSAC,
        5.0
    )

    if matrix is None or mask is None:
        return {
            "status": "geometric_verification_failed",
            "good_matches": int(good_count),
            "verified_matches": 0,
            "matching_region": None
        }

    verified_mask = mask.ravel().astype(bool)
    verified_matches = int(verified_mask.sum())

    match_ratio = verified_matches / good_count

    # Experimental acceptance criteria.
    MIN_VERIFIED_MATCHES = 12
    MIN_MATCH_RATIO = 0.50
    MIN_CROP_COVERAGE = 0.01
    MIN_PROJECTED_AREA_RATIO = 0.10

    # Allow small homography boundary estimation errors.
    # This is a provisional tolerance, not a calibrated threshold.
    BOUNDARY_TOLERANCE_RATIO = 0.03

    def reject(
        reason,
        coverage=None,
        area_ratio=None,
        diagnostics=None
    ):
        result = {
            "status": "no_match_found",
            "reason": reason,
            "good_matches": int(good_count),
            "verified_matches": verified_matches,
            "verified_match_ratio": round(match_ratio, 4),
            "crop_coverage": (
                round(coverage, 4)
                if coverage is not None else None
            ),
            "projected_area_ratio": (
                round(area_ratio, 4)
                if area_ratio is not None else None
            ),
            "matching_region": None
        }

        if diagnostics:
            result["diagnostics"] = diagnostics

        return result

    # 1. Check the absolute number of verified matches.
    if verified_matches < MIN_VERIFIED_MATCHES:
        return reject("Too few verified matches")

    # 2. Check the proportion of matches accepted by RANSAC.
    if match_ratio < MIN_MATCH_RATIO:
        return reject("Insufficient geometric match ratio")

    # 3. Check spatial distribution of verified features.
    inlier_points = points_cropped[verified_mask].reshape(-1, 2)

    hull = cv2.convexHull(inlier_points.astype(np.float32))
    hull_area = cv2.contourArea(hull)

    crop_height, crop_width = cropped.shape
    crop_area = crop_width * crop_height

    crop_coverage = hull_area / crop_area

    if crop_coverage < MIN_CROP_COVERAGE:
        return reject(
            "Verified features are too concentrated",
            coverage=crop_coverage
        )

    # 4. Project the crop corners into original-image coordinates.
    corners = np.float32([
        [0, 0],
        [crop_width - 1, 0],
        [crop_width - 1, crop_height - 1],
        [0, crop_height - 1]
    ]).reshape(-1, 1, 2)

    transformed_corners = cv2.perspectiveTransform(
        corners,
        matrix
    )

    if not np.isfinite(transformed_corners).all():
        return reject("Invalid geometric transformation")

    polygon = transformed_corners.reshape(-1, 2)

    # 5. Validate projected geometry.
    if not cv2.isContourConvex(
        polygon.astype(np.float32).reshape(-1, 1, 2)
    ):
        return reject("Invalid projected crop geometry")

    projected_area = abs(
        cv2.contourArea(polygon.astype(np.float32))
    )

    projected_area_ratio = projected_area / crop_area

    if projected_area_ratio < MIN_PROJECTED_AREA_RATIO:
        return reject(
            "Projected matching region is implausibly small",
            coverage=crop_coverage,
            area_ratio=projected_area_ratio
        )

    # 6. Check the projected crop against original image boundaries.
    original_height, original_width = original.shape

    tolerance_x = max(
        5,
        int(original_width * BOUNDARY_TOLERANCE_RATIO)
    )

    tolerance_y = max(
        5,
        int(original_height * BOUNDARY_TOLERANCE_RATIO)
    )

    min_x = float(polygon[:, 0].min())
    min_y = float(polygon[:, 1].min())
    max_x = float(polygon[:, 0].max())
    max_y = float(polygon[:, 1].max())

    diagnostics = {
        "projected_corners": np.round(polygon, 2).tolist(),
        "original_width": int(original_width),
        "original_height": int(original_height),
        "boundary_tolerance_x": int(tolerance_x),
        "boundary_tolerance_y": int(tolerance_y),
        "boundary_overflow": {
            "left": round(max(0, -min_x), 2),
            "top": round(max(0, -min_y), 2),
            "right": round(max(0, max_x - (original_width - 1)), 2),
            "bottom": round(max(0, max_y - (original_height - 1)), 2)
        }
    }

    # Reject projections that extend too far outside the original.
    if (
        min_x < -tolerance_x
        or min_y < -tolerance_y
        or max_x > (original_width - 1 + tolerance_x)
        or max_y > (original_height - 1 + tolerance_y)
    ):
        return reject(
            "Projected region extends beyond boundary tolerance",
            coverage=crop_coverage,
            area_ratio=projected_area_ratio,
            diagnostics=diagnostics
        )

    # 7. Clip the projected region to the original image.
    clipped_polygon = polygon.copy()

    clipped_polygon[:, 0] = np.clip(
        clipped_polygon[:, 0],
        0,
        original_width - 1
    )

    clipped_polygon[:, 1] = np.clip(
        clipped_polygon[:, 1],
        0,
        original_height - 1
    )

    x, y, region_width, region_height = cv2.boundingRect(
        clipped_polygon.astype(np.float32)
    )

    # Keep the bounding rectangle within the image dimensions.
    region_width = min(region_width, original_width - x)
    region_height = min(region_height, original_height - y)

    if region_width <= 0 or region_height <= 0:
        return reject(
            "Invalid matching region after clipping",
            coverage=crop_coverage,
            area_ratio=projected_area_ratio,
            diagnostics=diagnostics
        )

    return {
        "status": "match_found",
        "good_matches": int(good_count),
        "verified_matches": verified_matches,
        "verified_match_ratio": round(match_ratio, 4),
        "crop_coverage": round(crop_coverage, 4),
        "projected_area_ratio": round(projected_area_ratio, 4),
        "boundary_tolerance_used": {
            "x": int(tolerance_x),
            "y": int(tolerance_y)
        },
        "matching_region": {
            "x": int(x),
            "y": int(y),
            "width": int(region_width),
            "height": int(region_height)
        }
    }
