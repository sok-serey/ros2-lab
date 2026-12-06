"""Session 8 - a service server that answers after 0.5 s."""
import time

import rclpy
from example_interfaces.srv import AddTwoInts
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node


class Adder(Node):
    def __init__(self):
        super().__init__('adder_server')
        self.create_service(AddTwoInts, 'add_two_ints', self.on_request)

    def on_request(self, req, res):
        time.sleep(0.5)
        res.sum = req.a + req.b
        return res


def main(args=None):
    rclpy.init(args=args)
    node = Adder()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
