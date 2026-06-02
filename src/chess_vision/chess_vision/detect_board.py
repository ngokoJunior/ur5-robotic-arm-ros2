import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2
import numpy as np


class DetectBoard(Node):

    def __init__(self):
        super().__init__("detect_board")

        self.bridge = CvBridge()

        self.subscription = self.create_subscription(
            Image,
            "/image_raw",
            self.image_callback,
            10
        )

        self.dictionary = cv2.aruco.Dictionary_get(
            cv2.aruco.DICT_4X4_50
        )

        self.parameters = cv2.aruco.DetectorParameters_create()

    def image_callback(self, msg):
        frame = self.bridge.imgmsg_to_cv2(
        msg,
        desired_encoding="bgr8"
        )

        corners, ids, rejected = cv2.aruco.detectMarkers(
            frame,
            self.dictionary,
            parameters=self.parameters
        )

        if ids is not None and len(ids) >= 4:

            cv2.aruco.drawDetectedMarkers(frame, corners, ids)

            marker_dict = {}

            for i, marker_id in enumerate(ids.flatten()):

                marker_dict[marker_id] = corners[i][0]

            required_ids = [1,2,3,4]

            if all(marker_id in marker_dict for marker_id in required_ids):

                top_left = marker_dict[1][0]
                top_right = marker_dict[2][1]
                bottom_right = marker_dict[3][2]
                bottom_left = marker_dict[4][3]

                pts_src = np.array([
                    top_left,
                    top_right,
                    bottom_right,
                    bottom_left
                ], dtype=np.float32)

                board_size = 800

                pts_dst = np.array([
                    [0,0],
                    [board_size,0],
                    [board_size,board_size],
                    [0,board_size]
                ], dtype=np.float32)

                matrix = cv2.getPerspectiveTransform(
                    pts_src,
                    pts_dst
                )

                warped = cv2.warpPerspective(
                    frame,
                    matrix,
                    (board_size, board_size)
                )
                margin_x = 57
                margin_y = 13

                chess = warped[
                    margin_y:board_size - margin_y,
                    margin_x:board_size - margin_x
                ]

                chess = cv2.resize(chess, (800, 800))
                chess_clean = chess.copy()
                grid_img = chess.copy()
                square_size = 800 // 8

                for row in range(8):

                    for col in range(8):

                        

                        x1 = col * square_size
                        y1 = row * square_size

                        x2 = x1 + square_size
                        y2 = y1 + square_size
                        #case_img = chess_clean[y1:y2, x1:x2]
                        
                        cv2.rectangle(
                            grid_img,
                            (x1, y1),
                            (x2, y2),
                            (0,255,0),
                            2
                        )

                        cv2.putText(
                            grid_img,
                            f"{row},{col}",
                            (x1 + 8, y1 + 25),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            0.5,
                            (0,0,255),
                            1
                        )
    
                        
                target_row=6
                target_col=2
                X1 = target_col * square_size
                Y1 = target_row * square_size

                X2 = X1 + square_size
                Y2 = Y1 + square_size
                case_img = chess_clean[Y1:Y2, X1:X2 ]
                cv2.imshow("case_6_3", case_img)
                cv2.imshow("Top Down Board", grid_img)
                

            cv2.imshow("Original", frame)
            

            cv2.waitKey(1)


def main(args=None):

    rclpy.init(args=args)

    node = DetectBoard()

    rclpy.spin(node)

    node.destroy_node()

    cv2.destroyAllWindows()

    rclpy.shutdown()


if __name__ == "__main__":
    main()