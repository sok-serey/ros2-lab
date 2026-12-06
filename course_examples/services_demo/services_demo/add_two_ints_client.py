"""Session 5 - service client.   ros2 run services_demo add_two_ints_client 3 4"""
import sys

import rclpy
from example_interfaces.srv import AddTwoInts
from rclpy.node import Node


def main(args=None):
    rclpy.init(args=args)
    argv = rclpy.utilities.remove_ros_args(sys.argv)
    if len(argv) != 3:
        print('usage: add_two_ints_client A B')
        return
    node = Node('add_two_ints_client')
    client = node.create_client(AddTwoInts, 'add_two_ints')
    while not client.wait_for_service(timeout_sec=1.0):
        node.get_logger().info('Waiting for /add_two_ints ...')

    request = AddTwoInts.Request()
    request.a, request.b = int(argv[1]), int(argv[2])
    future = client.call_async(request)               # never blocks the node
    rclpy.spin_until_future_complete(node, future)     # spin until the answer arrives
    node.get_logger().info(f'Result: {future.result().sum}')
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
