"""Session 5 - call /turn.    ros2 run services_demo turn_client 90"""
import sys

import rclpy
from course_interfaces.srv import Turn
from rclpy.node import Node


def main(args=None):
    rclpy.init(args=args)
    argv = rclpy.utilities.remove_ros_args(sys.argv)
    angle = float(argv[1]) if len(argv) > 1 else 90.0
    node = Node('turn_client')
    client = node.create_client(Turn, 'turn')
    if not client.wait_for_service(timeout_sec=5.0):
        node.get_logger().error('/turn not available - is turn_server running?')
        return
    future = client.call_async(Turn.Request(angle_deg=angle))
    rclpy.spin_until_future_complete(node, future)
    r = future.result()
    node.get_logger().info(f'success={r.success}  yaw={r.final_yaw_deg:.1f} deg  ({r.message})')
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
