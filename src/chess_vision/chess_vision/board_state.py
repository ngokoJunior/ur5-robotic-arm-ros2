import os
import cv2
import numpy as np
import rclpy
import time
import glob
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge


class BoardState(Node):

    def __init__(self):
        super().__init__("board_state")
        self.bridge = CvBridge()
        self.empty_path = "empty_board.png"
        self.templates = {}
        self.load_templates()
        

        self.dictionary = cv2.aruco.Dictionary_get(cv2.aruco.DICT_4X4_50)
        self.parameters = cv2.aruco.DetectorParameters_create()

        self.empty_board = None
        if os.path.exists(self.empty_path):
            self.empty_board = cv2.imread(self.empty_path)
            self.get_logger().info("Empty board loaded.")

        self.sub = self.create_subscription(
            Image,
            "/image_raw",
            self.image_callback,
            10
        )

    def get_top_down_board(self, frame):
        corners, ids, _ = cv2.aruco.detectMarkers(
            frame,
            self.dictionary,
            parameters=self.parameters
        )

        if ids is None or len(ids) < 4:
            return None

        marker_dict = {}
        for i, marker_id in enumerate(ids.flatten()):
            marker_dict[marker_id] = corners[i][0]

        required_ids = [1, 2, 3, 4]
        if not all(mid in marker_dict for mid in required_ids):
            return None

        top_left = marker_dict[1][0]
        top_right = marker_dict[2][1]
        bottom_right = marker_dict[3][2]
        bottom_left = marker_dict[4][3]

        pts_src = np.array(
            [top_left, top_right, bottom_right, bottom_left],
            dtype=np.float32
        )

        board_size = 800

        pts_dst = np.array(
            [
                [0, 0],
                [board_size, 0],
                [board_size, board_size],
                [0, board_size],
            ],
            dtype=np.float32
        )

        matrix = cv2.getPerspectiveTransform(pts_src, pts_dst)

        warped = cv2.warpPerspective(
            frame,
            matrix,
            (board_size, board_size)
        )

        # Ajuste ces valeurs selon ton crop actuel
        margin_x = 57
        margin_y = 13

        chess = warped[
            margin_y:board_size - margin_y,
            margin_x:board_size - margin_x
        ]

        chess = cv2.resize(chess, (800, 800))

        return chess

    def detect_occupancy(self, current_board):
        board_state = np.zeros((8, 8), dtype=int)
        piece_state = [["empty" for _ in range(8)] for _ in range(8)]

        square_size = 800 // 8
        margin = 15
        threshold = 25

        debug_img = current_board.copy()

        for row in range(8):
            for col in range(8):
                x1 = col * square_size
                y1 = row * square_size
                x2 = x1 + square_size
                y2 = y1 + square_size

                current_case = current_board[y1:y2, x1:x2]
                empty_case = self.empty_board[y1:y2, x1:x2]

                current_roi = current_case[
                    margin:square_size - margin,
                    margin:square_size - margin
                ]

                empty_roi = empty_case[
                    margin:square_size - margin,
                    margin:square_size - margin
                ]

                diff = cv2.absdiff(current_roi, empty_roi)
                gray = cv2.cvtColor(diff, cv2.COLOR_BGR2GRAY)

                occupancy_score = np.mean(gray)

                if occupancy_score > threshold:
                    board_state[row, col] = 1
                    label, class_score = self.classify_piece(current_case)
                    print(f"Case ({row},{col}) -> {label}, score={class_score:.3f}")
                    piece_state[row][col] = label
                    color = (255,0,0)
                else:
                    board_state[row, col] = 0
                    piece_state[row][col] = "empty"
                    color = (0, 255, 0)
                    label = "E"
                    display_score = occupancy_score

                cv2.rectangle(debug_img, (x1, y1), (x2, y2), color, 2)

                cv2.putText(
                    debug_img,
                    f"{label} {display_score:.2f}",
                    (x1 + 5, y1 + 25),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.45,
                    color,
                    1
                )

        return board_state,piece_state, debug_img

    
    def save_occupied_cases(self,chess_clean,board_state,label="unknown"):
        folder = f"dataset/{label}"
        os.makedirs(folder, exist_ok=True)
        timestamp = int(time.time())

        saved_count=0
        square_size = 800 // 8
        for row in range(8):
            for col in range (8):
                if board_state[row,col]==1:
                    x1 = col * square_size
                    y1 = row * square_size

                    x2 = x1 + square_size
                    y2 = y1 + square_size
                    
                    case_img=chess_clean[y1:y2,x1:x2]
                    filename = f"{folder}/{label}_{timestamp}_{row}_{col}.png"

                    cv2.imwrite(filename, case_img)
                    saved_count += 1
        self.get_logger().info(
            f"Saved {saved_count} occupied cases in {folder}")
        return 
    
    def load_templates(self):
        dataset_path="/home/junior/Bras_robot/ur5_ws/src/chess_vision/chess_vision/dataset"
        labels=["pawnW","BishopW"]
        for label in labels:
            self.templates[label]=[]
            files=glob.glob(os.path.join(dataset_path, label, "*.png"))

            for file in files:
                img=cv2.imread(file)

                if img is None:
                    continue

                gray=cv2.cvtColor(img,cv2.COLOR_BGR2GRAY)
                gray=cv2.resize(gray,(100,100))
                self.templates[label].append(gray)
        self.get_logger().info(f"Loaded templates: {self.templates.keys()}")
    
    def classify_piece(self, case_img):

        if not any(len(t) > 0 for t in self.templates.values()):
                return "unknown", 0.0
        case_gray = cv2.cvtColor(case_img, cv2.COLOR_BGR2GRAY)
        case_gray = cv2.resize(case_gray, (100, 100))

        best_label = "unknown"
        best_score = -1.0

        for label, templates in self.templates.items():
            for template in templates:
                score = cv2.matchTemplate(
                    case_gray,
                    template,
                    cv2.TM_CCOEFF_NORMED
                )[0][0]

                if score > best_score:
                    best_score = score
                    best_label = label

        if best_score < 0.3:
            best_label = "unknown"
        

        return best_label, best_score


    def image_callback(self, msg):
        frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding="bgr8")

        chess = self.get_top_down_board(frame)

        if chess is None:
            cv2.imshow("Original", frame)
            cv2.waitKey(1)
            return

        chess_clean = chess.copy()   # image propre pour la détection
        debug_img = chess.copy()
        key = cv2.waitKey(1) & 0xFF

        if key == ord("s"):
            cv2.imwrite(self.empty_path, chess_clean)
            self.empty_board = chess_clean.copy()
            self.get_logger().info("Empty board saved.")

        if self.empty_board is not None:
            board_state,piece_state,debug_img = self.detect_occupancy(chess_clean)
            
            #print("\n=== BOARD STATE ===")
            #print(board_state)
            #for row in piece_state:
            #    print(row)
            if key == ord("p"):
                 self.save_occupied_cases(chess_clean, board_state, label="BishopW")

            cv2.imshow("Board State", debug_img)
        else:
            cv2.putText(
                chess,
                "Press S to save empty board",
                (40, 40),
                cv2.FONT_HERSHEY_SIMPLEX,
                1,
                (0, 0, 255),
                2
            )
            cv2.imshow("Board State", debug_img)

        cv2.imshow("Original", frame)
        


def main(args=None):
    rclpy.init(args=args)

    node = BoardState()

    rclpy.spin(node)

    node.destroy_node()
    cv2.destroyAllWindows()
    rclpy.shutdown()


if __name__ == "__main__":
    main()