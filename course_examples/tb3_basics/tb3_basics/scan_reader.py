"""Session 3 - read the LiDAR: distance in front, left and right.

IMPORTANT: /scan is published "best effort" -> subscribe with qos_profile_sensor_data.
"""
import math

import rclpy
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import LaserScan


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


class ScanReader(Node):
    def __init__(self):
        super().__init__('scan_reader')
        self.scan = None
        self.create_subscription(LaserScan, 'scan', self.on_scan, qos_profile_sensor_data)
        self.create_timer(0.5, self.report)                  # print at 2 Hz only

    def on_scan(self, msg):
        self.scan = msg

    def report(self):
        if self.scan is None:
            self.get_logger().info('Waiting for /scan ...')
            return
        front = sector_min(self.scan, 0, 15)
        left = sector_min(self.scan, 90, 15)
        right = sector_min(self.scan, -90, 15)
        self.get_logger().info(f'front {front:5.2f} m | left {left:5.2f} m | right {right:5.2f} m')


def main(args=None):
    rclpy.init(args=args)
    node = ScanReader()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
