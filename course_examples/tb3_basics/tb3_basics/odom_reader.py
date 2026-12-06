"""Session 3 - where am I?  x, y (m) and yaw (deg) from /odom."""
import math

import rclpy
from nav_msgs.msg import Odometry
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node


def yaw_from_quaternion(q):
    """Rotation around z (rad) from a geometry_msgs/Quaternion."""
    return math.atan2(2.0 * (q.w * q.z + q.x * q.y), 1.0 - 2.0 * (q.y * q.y + q.z * q.z))


class OdomReader(Node):
    def __init__(self):
        super().__init__('odom_reader')
        self.odom = None
        self.create_subscription(Odometry, 'odom', self.on_odom, 10)
        self.create_timer(0.5, self.report)

    def on_odom(self, msg):
        self.odom = msg

    def report(self):
        if self.odom is None:
            return
        p = self.odom.pose.pose.position
        yaw = math.degrees(yaw_from_quaternion(self.odom.pose.pose.orientation))
        self.get_logger().info(f'x {p.x:6.2f} m | y {p.y:6.2f} m | yaw {yaw:7.1f} deg')


def main(args=None):
    rclpy.init(args=args)
    node = OdomReader()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
