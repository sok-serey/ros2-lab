"""Session 6 - action client.

ros2 run actions_demo move_distance_client 1.0            # drive 1 m
ros2 run actions_demo move_distance_client 2.0 0.2 3      # 2 m at 0.2 m/s, cancel after 3 s
"""
import sys

import rclpy
from course_interfaces.action import MoveDistance
from rclpy.action import ActionClient
from rclpy.node import Node


class MoveClient(Node):
    def __init__(self):
        super().__init__('move_distance_client')
        self.client = ActionClient(self, MoveDistance, 'move_distance')
        self.done = False

    def send(self, distance, speed, cancel_after):
        self.client.wait_for_server()
        goal = MoveDistance.Goal(distance=distance, speed=speed)
        self.get_logger().info(f'Sending goal: {distance} m')
        future = self.client.send_goal_async(goal, feedback_callback=self.on_feedback)
        future.add_done_callback(self.on_goal_response)
        self.cancel_after = cancel_after

    def on_goal_response(self, future):
        self.goal_handle = future.result()
        if not self.goal_handle.accepted:
            self.get_logger().warn('Goal rejected')
            self.done = True
            return
        self.get_logger().info('Goal accepted')
        self.goal_handle.get_result_async().add_done_callback(self.on_result)
        if self.cancel_after > 0:
            self.cancel_timer = self.create_timer(self.cancel_after, self.cancel)

    def on_feedback(self, msg):
        fb = msg.feedback
        self.get_logger().info(f'traveled {fb.traveled:.2f} m, remaining {fb.remaining:.2f} m')

    def cancel(self):
        self.cancel_timer.cancel()
        self.get_logger().info('Cancelling ...')
        self.goal_handle.cancel_goal_async()

    def on_result(self, future):
        r = future.result().result
        self.get_logger().info(f'Result: success={r.success}, traveled={r.traveled:.2f} m')
        self.done = True


def main(args=None):
    rclpy.init(args=args)
    argv = rclpy.utilities.remove_ros_args(sys.argv)
    distance = float(argv[1]) if len(argv) > 1 else 1.0
    speed = float(argv[2]) if len(argv) > 2 else 0.15
    cancel_after = float(argv[3]) if len(argv) > 3 else 0.0
    node = MoveClient()
    node.send(distance, speed, cancel_after)
    while rclpy.ok() and not node.done:
        rclpy.spin_once(node, timeout_sec=0.1)
    node.destroy_node()
    rclpy.try_shutdown()


if __name__ == '__main__':
    main()
