"""Session 7 - publish a MOVING frame: a 'carrot' circling around the robot."""
import math

import rclpy
from geometry_msgs.msg import TransformStamped
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from tf2_ros import TransformBroadcaster


class CarrotFrame(Node):
    def __init__(self):
        super().__init__('carrot_frame')
        self.radius = self.declare_parameter('radius', 0.5).value
        self.broadcaster = TransformBroadcaster(self)
        self.create_timer(0.05, self.on_timer)     # 20 Hz

    def on_timer(self):
        now = self.get_clock().now()
        a = 0.5 * now.nanoseconds * 1e-9          # 0.5 rad/s
        t = TransformStamped()
        t.header.stamp = now.to_msg()
        t.header.frame_id = 'base_footprint'
        t.child_frame_id = 'carrot'
        t.transform.translation.x = self.radius * math.cos(a)
        t.transform.translation.y = self.radius * math.sin(a)
        t.transform.rotation.w = 1.0
        self.broadcaster.sendTransform(t)


def main(args=None):
    rclpy.init(args=args)
    node = CarrotFrame()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
