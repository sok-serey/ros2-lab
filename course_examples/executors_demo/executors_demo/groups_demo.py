"""Session 8 - the same two timers, four ways.

ros2 run executors_demo groups_demo --ros-args -p mode:=single
  mode: single | multi_same | multi_separate | reentrant
"""
import threading
import time

import rclpy
from rclpy.callback_groups import MutuallyExclusiveCallbackGroup, ReentrantCallbackGroup
from rclpy.executors import (ExternalShutdownException, MultiThreadedExecutor,
                             SingleThreadedExecutor)
from rclpy.node import Node


class GroupsDemo(Node):
    def __init__(self):
        super().__init__('groups_demo')
        self.mode = self.declare_parameter('mode', 'single').value
        self.t0 = time.monotonic()
        if self.mode in ('single', 'multi_same'):
            g1 = g2 = MutuallyExclusiveCallbackGroup()        # one group for both
        elif self.mode == 'multi_separate':
            g1, g2 = MutuallyExclusiveCallbackGroup(), MutuallyExclusiveCallbackGroup()
        else:                                                  # reentrant
            g1 = g2 = ReentrantCallbackGroup()
        self.create_timer(0.2, self.fast, callback_group=g1)
        self.create_timer(1.0, self.slow, callback_group=g2)
        self.get_logger().info(f'mode = {self.mode}')

    def log(self, text):
        t = time.monotonic() - self.t0
        self.get_logger().info(f'{t:6.2f}s  [{threading.current_thread().name:>12}] {text}')

    def fast(self):
        self.log('fast')

    def slow(self):
        self.log('slow START')
        time.sleep(1.5)            # longer than its own period!
        self.log('slow END')


def main(args=None):
    rclpy.init(args=args)
    node = GroupsDemo()
    executor = SingleThreadedExecutor() if node.mode == 'single' \
        else MultiThreadedExecutor(num_threads=4)
    executor.add_node(node)
    try:
        executor.spin()
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
