import cv2

aruco = cv2.aruco

dictionary = aruco.Dictionary_get(aruco.DICT_4X4_50)

board = aruco.CharucoBoard_create(
    squaresX=7,
    squaresY=5,
    squareLength=0.04,
    markerLength=0.02,
    dictionary=dictionary
)

img = board.draw((1000, 700))

cv2.imwrite("charuco_board.png", img)

print("charuco_board.png generated")