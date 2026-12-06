"""Mini-project - TurtleBot3 mission through the door, using odometry + LiDAR.

ros2 launch tb3_mission mission_world.launch.py        # terminal 1
ros2 run tb3_mission mission                           # terminal 2
"""
import math

import rclpy
from geometry_msgs.msg import TwistStamped
from nav_msgs.msg import Odometry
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


def yaw_from_quaternion(q):
    """Rotation around z (rad) from a geometry_msgs/Quaternion."""
    return math.atan2(2.0 * (q.w * q.z + q.x * q.y), 1.0 - 2.0 * (q.y * q.y + q.z * q.z))


def wrap(a):
    """Angle to [-pi, pi]."""
    return math.atan2(math.sin(a), math.cos(a))


# The mission: a list of steps.  ('forward', metres) or ('turn', degrees, + = left)
PLAN = [
    ('forward', 1.6),
    ('turn', 90.0),
    ('forward', 3.5),
    ('turn', -90.0),
    ('forward', 1.0),
]


class Mission(Node):
    def __init__(self):
        super().__init__('mission')
        self.speed = self.declare_parameter('speed', 0.15).value
        self.safety_distance = self.declare_parameter('safety_distance', 0.25).value
        self.pub = self.create_publisher(TwistStamped, 'cmd_vel', 10)
        self.create_subscription(Odometry, 'odom', self.on_odom, 10)
        self.create_subscription(LaserScan, 'scan', self.on_scan, qos_profile_sensor_data)

        self.x = self.y = self.yaw = None      # filled by on_odom
        self.front = math.inf                  # filled by on_scan
        self.step = 0                          # index in PLAN
        self.step_start = None                 # pose when the current step started
        self.create_timer(0.05, self.control)  # 20 Hz

    # ------------------------------------------------------------ sensors --
    def on_odom(self, msg):
        p = msg.pose.pose.position
        self.x, self.y = p.x, p.y
        self.yaw = yaw_from_quaternion(msg.pose.pose.orientation)

    def on_scan(self, msg):
        self.front = sector_min(msg, 0, 15)

    # ------------------------------------------------------- state machine --
    def control(self):
        if self.x is None:
            return                                   # no odometry yet
        if self.step >= len(PLAN):
            self.stop()                              # mission complete
            return

        kind, value = PLAN[self.step]
        if self.step_start is None:                  # first tick of a new step
            self.step_start = (self.x, self.y, self.yaw)
            self.get_logger().info(f'Step {self.step + 1}/{len(PLAN)}: {kind} {value}')

        if kind == 'forward':
            done = self.do_forward(value)
        else:
            done = self.do_turn(value)

        if done:
            self.stop()
            self.step += 1
            self.step_start = None

    def do_forward(self, distance):
        """Drive straight. Return True when `distance` metres have been travelled."""
        x0, y0, _ = self.step_start
        traveled = math.hypot(self.x - x0, self.y - y0)
        # TODO 1: safety - if self.front < self.safety_distance: stop, warn, return False
        # TODO 2: slow down for the last 0.2 m to stop more precisely
        if traveled >= distance:
            return True
        self.pub.publish(make_cmd(self, v=self.speed))
        return False

    def do_turn(self, angle_deg):
        """Rotate in place. Return True when the robot has turned `angle_deg` degrees."""
        _, _, yaw0 = self.step_start
        target = wrap(yaw0 + math.radians(angle_deg))
        error = wrap(target - self.yaw)
        # TODO 3: return True when abs(error) is smaller than 1 degree
        # TODO 4: publish an angular speed proportional to error (P-controller),
        #         limited to [-1.0, 1.0] rad/s, with a small minimum of 0.1 rad/s
        return False

    def stop(self):
        self.pub.publish(make_cmd(self))


def main(args=None):
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    node = Mission()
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
