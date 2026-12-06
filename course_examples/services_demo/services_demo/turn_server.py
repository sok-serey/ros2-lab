"""Session 5 - a robot service: /turn rotates TurtleBot3 by angle_deg using odometry.

The service callback waits until the turn is finished, so it needs odometry to keep
arriving meanwhile -> MultiThreadedExecutor + a separate callback group (Session 8).
"""
import math
import time

import rclpy
from course_interfaces.srv import Turn
from geometry_msgs.msg import TwistStamped
from nav_msgs.msg import Odometry
from rclpy.callback_groups import MutuallyExclusiveCallbackGroup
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


def yaw_from_quaternion(q):
    """Rotation around z (rad) from a geometry_msgs/Quaternion."""
    return math.atan2(2.0 * (q.w * q.z + q.x * q.y), 1.0 - 2.0 * (q.y * q.y + q.z * q.z))


def wrap(a):
    return math.atan2(math.sin(a), math.cos(a))


class TurnServer(Node):
    def __init__(self):
        super().__init__('turn_server')
        self.yaw = None
        self.pub = self.create_publisher(TwistStamped, 'cmd_vel', 10)
        self.create_subscription(Odometry, 'odom', self.on_odom, 10)
        self.create_service(Turn, 'turn', self.on_turn,
                            callback_group=MutuallyExclusiveCallbackGroup())
        self.get_logger().info('Ready: /turn')

    def on_odom(self, msg):
        self.yaw = yaw_from_quaternion(msg.pose.pose.orientation)

    def on_turn(self, request, response):
        if self.yaw is None:
            response.success, response.message = False, 'no odometry yet'
            return response
        target = wrap(self.yaw + math.radians(request.angle_deg))
        t_end = time.monotonic() + 20.0
        while time.monotonic() < t_end:
            err = wrap(target - self.yaw)
            if abs(err) < math.radians(1.0):
                break
            w = max(-1.0, min(1.0, 1.5 * err))          # P-controller, limited
            if abs(w) < 0.15:
                w = math.copysign(0.15, w)               # small minimum speed
            self.pub.publish(make_cmd(self, w=w))
            time.sleep(0.05)
        self.stop()
        response.final_yaw_deg = math.degrees(self.yaw)
        response.success = abs(wrap(target - self.yaw)) < math.radians(2.0)
        response.message = 'done' if response.success else 'timeout'
        return response

    def stop(self):
        self.pub.publish(make_cmd(self))


def main(args=None):
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    node = TurnServer()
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
