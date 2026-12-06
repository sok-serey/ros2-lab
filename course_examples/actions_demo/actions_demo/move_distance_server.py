"""Session 6 - action server: drive a distance, report progress, allow cancel."""
import math
import time

import rclpy
from course_interfaces.action import MoveDistance
from geometry_msgs.msg import TwistStamped
from nav_msgs.msg import Odometry
from rclpy.action import ActionServer, CancelResponse, GoalResponse
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import ExternalShutdownException, MultiThreadedExecutor
from rclpy.node import Node
from rclpy.signals import SignalHandlerOptions


def make_cmd(node, v=0.0, w=0.0):
    """TurtleBot3 on Jazzy listens to geometry_msgs/TwistStamped on /cmd_vel."""
    msg = TwistStamped()
    msg.header.stamp = node.get_clock().now().to_msg()
    msg.header.frame_id = 'base_footprint'
    msg.twist.linear.x = float(v)     # forward speed  [m/s]   burger max ~0.22
    msg.twist.angular.z = float(w)    # turn speed     [rad/s] burger max ~2.84
    return msg


class MoveDistanceServer(Node):
    def __init__(self):
        super().__init__('move_distance_server')
        self.pos = None
        self.pub = self.create_publisher(TwistStamped, 'cmd_vel', 10)
        self.create_subscription(Odometry, 'odom', self.on_odom, 10)
        self.server = ActionServer(
            self, MoveDistance, 'move_distance',
            execute_callback=self.execute,
            goal_callback=self.on_goal,
            cancel_callback=self.on_cancel,
            callback_group=ReentrantCallbackGroup())
        self.get_logger().info('Ready: /move_distance')

    def on_odom(self, msg):
        p = msg.pose.pose.position
        self.pos = (p.x, p.y)

    def on_goal(self, goal):
        if goal.distance == 0.0 or abs(goal.distance) > 5.0:
            self.get_logger().warn(f'Rejecting distance {goal.distance}')
            return GoalResponse.REJECT
        return GoalResponse.ACCEPT

    def on_cancel(self, goal_handle):
        self.get_logger().info('Cancel requested')
        return CancelResponse.ACCEPT

    def execute(self, goal_handle):
        goal = goal_handle.request
        speed = goal.speed if goal.speed > 0.0 else 0.15
        speed = math.copysign(min(speed, 0.22), goal.distance)
        while self.pos is None:
            time.sleep(0.1)                          # wait for first odometry
        start = self.pos
        result = MoveDistance.Result()
        feedback = MoveDistance.Feedback()
        while rclpy.ok():
            traveled = math.dist(start, self.pos)
            if goal_handle.is_cancel_requested:
                self.stop()
                goal_handle.canceled()
                result.success, result.traveled = False, traveled
                return result
            if traveled >= abs(goal.distance):
                break
            self.pub.publish(make_cmd(self, v=speed))
            feedback.traveled = traveled
            feedback.remaining = abs(goal.distance) - traveled
            goal_handle.publish_feedback(feedback)
            time.sleep(0.05)                         # 20 Hz
        self.stop()
        goal_handle.succeed()
        result.success, result.traveled = True, math.dist(start, self.pos)
        self.get_logger().info(f'Goal reached: {result.traveled:.2f} m')
        return result

    def stop(self):
        self.pub.publish(make_cmd(self))


def main(args=None):
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    node = MoveDistanceServer()
    executor = MultiThreadedExecutor()
    executor.add_node(node)
    try:
        executor.spin()
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.stop()
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
