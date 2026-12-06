"""Session 8 - calling a service from INSIDE a callback.

ros2 run executors_demo deadlock_demo --ros-args -p fix:=false   -> hangs forever
ros2 run executors_demo deadlock_demo --ros-args -p fix:=true    -> works
(start `ros2 run executors_demo adder_server` first)
"""
import rclpy
from example_interfaces.srv import AddTwoInts
from rclpy.callback_groups import MutuallyExclusiveCallbackGroup
from rclpy.executors import (ExternalShutdownException, MultiThreadedExecutor,
                             SingleThreadedExecutor)
from rclpy.node import Node


class DeadlockDemo(Node):
    def __init__(self):
        super().__init__('deadlock_demo')
        self.fix = self.declare_parameter('fix', False).value
        self.n = 0
        client_group = MutuallyExclusiveCallbackGroup() if self.fix else None
        self.client = self.create_client(AddTwoInts, 'add_two_ints',
                                         callback_group=client_group)
        self.create_timer(1.0, self.on_timer)

    def on_timer(self):
        self.n += 1
        self.get_logger().info(f'Timer {self.n}: calling service (synchronous) ...')
        res = self.client.call(AddTwoInts.Request(a=self.n, b=100))   # BLOCKS
        self.get_logger().info(f'   ... answer {res.sum}')


def main(args=None):
    rclpy.init(args=args)
    node = DeadlockDemo()
    executor = MultiThreadedExecutor() if node.fix else SingleThreadedExecutor()
    executor.add_node(node)
    node.get_logger().info(f'fix={node.fix}  executor={type(executor).__name__}')
    try:
        executor.spin()
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
