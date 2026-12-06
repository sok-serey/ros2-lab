"""Session 8 - ONE thread: a slow callback blocks everything else.

Watch the 'fast' timer stop ticking while 'slow' is busy.
"""
import threading
import time

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node


class BlockingDemo(Node):
    def __init__(self):
        super().__init__('blocking_demo')
        self.t0 = time.monotonic()
        self.create_timer(0.2, self.fast)
        self.create_timer(2.0, self.slow)

    def log(self, text):
        t = time.monotonic() - self.t0
        self.get_logger().info(f'{t:6.2f}s  [{threading.current_thread().name}] {text}')

    def fast(self):
        self.log('fast tick')

    def slow(self):
        self.log('slow START (busy 1.5 s)')
        time.sleep(1.5)                        # pretend to do heavy work
        self.log('slow END')


def main(args=None):
    rclpy.init(args=args)
    node = BlockingDemo()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
