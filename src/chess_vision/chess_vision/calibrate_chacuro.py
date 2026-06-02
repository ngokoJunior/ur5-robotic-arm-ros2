import cv2
import glob
import yaml
import numpy as np


aruco = cv2.aruco

dictionary = aruco.Dictionary_get(aruco.DICT_4X4_50)

board = aruco.CharucoBoard_create(
    squaresX=7,
    squaresY=5,
    squareLength=0.04,
    markerLength=0.02,
    dictionary=dictionary
)

all_corners = []
all_ids = []
image_size = None

images = glob.glob("calib_images/*.png")

if len(images) == 0:
    raise RuntimeError("No calibration images found in calib_images/")

for image_path in images:
    img = cv2.imread(image_path)

    if img is None:
        continue

    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    if image_size is None:
        image_size = gray.shape[::-1]

    corners, ids, _ = aruco.detectMarkers(
        gray,
        dictionary
    )

    if ids is None:
        print(f"No markers detected in {image_path}")
        continue
    else:
        print(f"{image_path}: {len(ids)} markers detected")

    ret, charuco_corners, charuco_ids = aruco.interpolateCornersCharuco(
        markerCorners=corners,
        markerIds=ids,
        image=gray,
        board=board
    )

    if charuco_ids is not None and len(charuco_ids) >= 4:
        all_corners.append(charuco_corners)
        all_ids.append(charuco_ids)

        debug = img.copy()
        aruco.drawDetectedMarkers(debug, corners, ids)
        aruco.drawDetectedCornersCharuco(debug, charuco_corners, charuco_ids)

        cv2.imshow("Detected ChArUco", debug)
        cv2.waitKey(100)

        print(f"Used {image_path}")
    else:
        print(f"Not enough ChArUco corners in {image_path}")

cv2.destroyAllWindows()

if len(all_corners) < 4:
    raise RuntimeError("Not enough valid calibration images.")

ret, camera_matrix, dist_coeffs, rvecs, tvecs = aruco.calibrateCameraCharuco(
    charucoCorners=all_corners,
    charucoIds=all_ids,
    board=board,
    imageSize=image_size,
    cameraMatrix=None,
    distCoeffs=None
)

print("\nCalibration RMS error:", ret)
print("\nCamera matrix:")
print(camera_matrix)
print("\nDistortion coefficients:")
print(dist_coeffs)

calibration_data = {
    "image_width": int(image_size[0]),
    "image_height": int(image_size[1]),
    "camera_matrix": camera_matrix.tolist(),
    "distortion_coefficients": dist_coeffs.tolist(),
    "rms_error": float(ret)
}

with open("camera_calibration.yaml", "w") as f:
    yaml.dump(calibration_data, f)

print("\ncamera_calibration.yaml saved.")