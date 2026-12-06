"""Session 3 - drive forward and stop `stop_distance` metres before an obstacle.

ros2 run tb3_basics stop_before_wall --ros-args -p stop_distance:=0.5
"""
import math

import rclpy
from geometry_msgs.msg import TwistStamped
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from rclpy.signals import SignalHandlerOptions
from sensor_msgs.msg import LaserScan


def make_cmd(node, v=0.0, w=0.0):
    """TurtleBot3 on Jazzy listens to geometry_msgs/TwistStamped on /cmd_vel."""
    msg = TwistStamped()
    msg.header.stamp = node.get_clock().now().to_msg()
    msg.header.frame_id = 'base_footprint'
    msg.twist.linear.x = float(v)     # forward speed  [m/s]   burger max ~0.22
    msg.twist.angular.z = float(w)    # turn speed     [rad/s] burger max ~2.84
    return msg


def sector_min(scan, center_deg, half_width_deg):
    """Smallest valid range (m) inside [center - half, center + half] degrees."""
    best = math.inf
    for i, r in enumerate(scan.ranges):
        if not (scan.range_min < r < scan.range_max):
            continue                                  # skip 0, inf and nan
        a = scan.angle_min + i * scan.angle_increment
        d = math.degrees(math.atan2(math.sin(a), math.cos(a))) - center_deg
        d = (d + 180.0) % 360.0 - 180.0
        if abs(d) <= half_width_deg:
            best = min(best, r)
    return best


class StopBeforeWall(Node):
    def __init__(self):
        super().__init__('stop_before_wall')
        self.speed = self.declare_parameter('speed', 0.15).value
        self.stop_distance = self.declare_parameter('stop_distance', 0.5).value
        self.front = math.inf
        self.stopped = False
        self.pub = self.create_publisher(TwistStamped, 'cmd_vel', 10)
        self.create_subscription(LaserScan, 'scan', self.on_scan, qos_profile_sensor_data)
        self.create_timer(0.1, self.control)              # 10 Hz control loop

    def on_scan(self, msg):
        self.front = sector_min(msg, 0, 15)

    def control(self):
        if self.front > self.stop_distance:
            self.pub.publish(make_cmd(self, v=self.speed))
            self.stopped = False
        else:
            self.stop()
            if not self.stopped:
                self.get_logger().warn(f'Obstacle at {self.front:.2f} m - stopping!')
                self.stopped = True

    def stop(self):
        self.pub.publish(make_cmd(self))


def main(args=None):
    # NO signal handler: Ctrl+C raises KeyboardInterrupt but ROS stays alive,
    # so we can still publish a final STOP command before shutting down.
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    node = StopBeforeWall()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.stop()
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
