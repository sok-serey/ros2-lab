"""Session 4 - prints what arrives on /chatter (topic can be remapped)."""
import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_msgs.msg import String


class EchoListener(Node):
    def __init__(self):
        super().__init__('echo_listener')
        self.create_subscription(String, 'chatter', self.on_msg, 10)

    def on_msg(self, msg):
        self.get_logger().info(f'[{self.get_namespace()}] {msg.data}')


def main(args=None):
    rclpy.init(args=args)
    node = EchoListener()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
