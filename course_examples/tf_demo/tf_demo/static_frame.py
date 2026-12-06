"""Session 7 - publish a FIXED frame: a camera mounted on the robot."""
import rclpy
from geometry_msgs.msg import TransformStamped
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from tf2_ros.static_transform_broadcaster import StaticTransformBroadcaster


class StaticFrame(Node):
    def __init__(self):
        super().__init__('static_frame')
        self.broadcaster = StaticTransformBroadcaster(self)
        t = TransformStamped()
        t.header.stamp = self.get_clock().now().to_msg()
        t.header.frame_id = 'base_footprint'      # parent
        t.child_frame_id = 'camera_mount'          # child
        t.transform.translation.x = 0.05           # 5 cm forward
        t.transform.translation.z = 0.20           # 20 cm up
        t.transform.rotation.w = 1.0               # no rotation
        self.broadcaster.sendTransform(t)          # sent once, kept forever
        self.get_logger().info('base_footprint -> camera_mount published')


def main(args=None):
    rclpy.init(args=args)
    node = StaticFrame()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
