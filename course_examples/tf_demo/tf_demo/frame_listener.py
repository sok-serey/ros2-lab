"""Session 7 - ask TF: where is `target` seen from `source`?

ros2 run tf_demo frame_listener --ros-args -p source:=odom -p target:=base_footprint
"""
import math

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.time import Time
from tf2_ros import TransformException
from tf2_ros.buffer import Buffer
from tf2_ros.transform_listener import TransformListener


class FrameListener(Node):
    def __init__(self):
        super().__init__('frame_listener')
        self.source = self.declare_parameter('source', 'base_footprint').value
        self.target = self.declare_parameter('target', 'carrot').value
        self.buffer = Buffer()
        self.listener = TransformListener(self.buffer, self)
        self.create_timer(1.0, self.on_timer)

    def on_timer(self):
        try:
            t = self.buffer.lookup_transform(self.source, self.target, Time())  # latest
        except TransformException as e:
            self.get_logger().info(f'Not yet: {e}')
            return
        p = t.transform.translation
        d = math.hypot(p.x, p.y)
        bearing = math.degrees(math.atan2(p.y, p.x))
        self.get_logger().info(
            f'{self.target} in {self.source}: x={p.x:.2f} y={p.y:.2f} z={p.z:.2f} '
            f'| distance {d:.2f} m, bearing {bearing:.0f} deg')


def main(args=None):
    rclpy.init(args=args)
    node = FrameListener()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
