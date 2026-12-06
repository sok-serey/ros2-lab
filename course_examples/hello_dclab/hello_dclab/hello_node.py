"""Session 2 - the smallest useful ROS 2 node: a timer that logs a message."""
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node


class HelloNode(Node):
    def __init__(self):
        super().__init__('hello_node')          # name shown in `ros2 node list`
        self.count = 0
        self.timer = self.create_timer(1.0, self.on_timer)   # every 1.0 s
        self.get_logger().info('Hello DCLab! Node started.')

    def on_timer(self):
        self.count += 1
        self.get_logger().info(f'Hello DCLab #{self.count}')


def main(args=None):
    rclpy.init(args=args)
    node = HelloNode()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
