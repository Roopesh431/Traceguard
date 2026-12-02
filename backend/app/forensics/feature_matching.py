
import cv2
import numpy as np


def compare_with_orb(image_one: str, image_two: str) -> dict:
    img1 = cv2.imread(image_one, cv2.IMREAD_GRAYSCALE)
    img2 = cv2.imread(image_two, cv2.IMREAD_GRAYSCALE)

    if img1 is None or img2 is None:
        raise ValueError("Unable to read input images")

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
        points_one = [
            kp1[m.queryIdx].pt for m in good_matches
        ]

        points_two = [
            kp2[m.trainIdx].pt for m in good_matches
        ]

        matrix, mask = cv2.findHomography(
            np.float32(points_one),
            np.float32(points_two),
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
