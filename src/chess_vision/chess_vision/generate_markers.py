import cv2
import os

aruco = cv2.aruco

dictionary = aruco.getPredefinedDictionary(
    aruco.DICT_4X4_50
)

os.makedirs("markers", exist_ok=True)

for marker_id in range(4):

    img = aruco.drawMarker(dictionary, marker_id, 400)

    cv2.imwrite(
        f"markers/marker_{marker_id}.png",
        img
    )

print("Markers generated.")