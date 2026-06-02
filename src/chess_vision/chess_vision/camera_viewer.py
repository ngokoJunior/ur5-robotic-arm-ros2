import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image
from cv_bridge import CvBridge
import cv2

class cameraViewer(Node):
    def __init__(self):
        super().__init__("camera_viewer")
        self.bridge=CvBridge()

        self.sub=self.create_subscription (Image,"/image_raw",self.image_callback,10)

    def image_callback(self,msg):
        frame = self.bridge.imgmsg_to_cv2(msg, desired_encoding="bgr8")
        cv2.imshow("Gazebo Camera", frame)
        cv2.waitKey(1)

def main():
        rclpy.init()
        node = cameraViewer()
        rclpy.spin(node)
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
        main()
