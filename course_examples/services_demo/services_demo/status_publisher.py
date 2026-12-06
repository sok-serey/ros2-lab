"""Session 5 - publish our own message type course_interfaces/msg/RobotStatus."""
import math

import rclpy
from course_interfaces.msg import RobotStatus
from nav_msgs.msg import Odometry
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node


def yaw_from_quaternion(q):
    """Rotation around z (rad) from a geometry_msgs/Quaternion."""
    return math.atan2(2.0 * (q.w * q.z + q.x * q.y), 1.0 - 2.0 * (q.y * q.y + q.z * q.z))


class StatusPublisher(Node):
    def __init__(self):
        super().__init__('status_publisher')
        self.odom = None
        self.pub = self.create_publisher(RobotStatus, 'robot_status', 10)
        self.create_subscription(Odometry, 'odom', lambda m: setattr(self, 'odom', m), 10)
        self.create_timer(0.5, self.on_timer)

    def on_timer(self):
        if self.odom is None:
            return
        o = self.odom
        msg = RobotStatus()
        msg.robot_name = 'burger'
        msg.x = o.pose.pose.position.x
        msg.y = o.pose.pose.position.y
        msg.yaw_deg = math.degrees(yaw_from_quaternion(o.pose.pose.orientation))
        msg.moving = abs(o.twist.twist.linear.x) > 0.01 or abs(o.twist.twist.angular.z) > 0.01
        self.pub.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    node = StatusPublisher()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
