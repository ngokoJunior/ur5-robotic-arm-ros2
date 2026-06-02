import os
import cv2
import rclpy

from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge


class CollectCalibImages(Node):
    def __init__(self):
        super().__init__("collect_calib_images")

        self.bridge = CvBridge()
        self.counter = 0
        self.folder = "calib_images"

        os.makedirs(self.folder, exist_ok=True)

        self.sub = self.create_subscription(
            Image,
            "/image_raw",
            self.image_callback,
            10
        )

    def image_callback(self, msg):
        frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding="bgr8")

        cv2.imshow("Calibration Camera", frame)

        key = cv2.waitKey(1) & 0xFF

        if key == ord("s"):
            filename = os.path.join(
                self.folder,
                f"calib_{self.counter:03d}.png"
            )

            cv2.imwrite(filename, frame)
            self.get_logger().info(f"Saved {filename}")

            self.counter += 1


def main(args=None):
    rclpy.init(args=args)

    node = CollectCalibImages()

    rclpy.spin(node)

    node.destroy_node()
    cv2.destroyAllWindows()
    rclpy.shutdown()


if __name__ == "__main__":
    main()