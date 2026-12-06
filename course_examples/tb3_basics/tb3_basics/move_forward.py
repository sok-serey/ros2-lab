"""Session 3 - drive straight for `duration` seconds, then stop.

ros2 run tb3_basics move_forward --ros-args -p speed:=0.15 -p duration:=3.0
"""
import rclpy
from geometry_msgs.msg import TwistStamped
from rclpy.executors import ExternalShutdownException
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


class MoveForward(Node):
    def __init__(self):
        super().__init__('move_forward')
        self.speed = self.declare_parameter('speed', 0.15).value
        self.duration = self.declare_parameter('duration', 3.0).value
        self.pub = self.create_publisher(TwistStamped, 'cmd_vel', 10)
        self.t0 = self.get_clock().now()
        self.timer = self.create_timer(0.1, self.on_timer)    # 10 Hz
        self.get_logger().info(f'Driving at {self.speed} m/s for {self.duration} s')

    def on_timer(self):
        elapsed = (self.get_clock().now() - self.t0).nanoseconds * 1e-9
        if elapsed < self.duration:
            self.pub.publish(make_cmd(self, v=self.speed))
        else:
            self.stop()
            self.get_logger().info('Done.')
            self.timer.cancel()
            raise SystemExit          # leave rclpy.spin()

    def stop(self):
        self.pub.publish(make_cmd(self))


def main(args=None):
    # NO signal handler: Ctrl+C raises KeyboardInterrupt but ROS stays alive,
    # so we can still publish a final STOP command before shutting down.
    rclpy.init(args=args, signal_handler_options=SignalHandlerOptions.NO)
    node = MoveForward()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException, SystemExit):
        pass
    finally:
        node.stop()
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
