"""Session 4 - a publisher configured by parameters (changeable while running).

ros2 run launch_params param_talker --ros-args -p text:="Hi" -p rate_hz:=5.0
ros2 param set /param_talker rate_hz 0.5
"""
import rclpy
from rcl_interfaces.msg import SetParametersResult
from rclpy.executors import ExternalShutdownException
from rclpy.node import Node
from std_msgs.msg import String


class ParamTalker(Node):
    def __init__(self):
        super().__init__('param_talker')
        self.declare_parameter('text', 'Hello DCLab')
        self.declare_parameter('rate_hz', 2.0)
        self.pub = self.create_publisher(String, 'chatter', 10)
        self.timer = self.create_timer(1.0 / self.get_parameter('rate_hz').value, self.on_timer)
        self.add_on_set_parameters_callback(self.on_params)   # validate + react to changes

    def on_timer(self):
        msg = String()
        msg.data = self.get_parameter('text').value
        self.pub.publish(msg)

    def on_params(self, params):
        for p in params:
            if p.name == 'rate_hz':
                if p.value <= 0.0:
                    return SetParametersResult(successful=False, reason='rate_hz must be > 0')
                self.timer.cancel()
                self.timer = self.create_timer(1.0 / p.value, self.on_timer)
                self.get_logger().info(f'New rate: {p.value} Hz')
        return SetParametersResult(successful=True)


def main(args=None):
    rclpy.init(args=args)
    node = ParamTalker()
    try:
        rclpy.spin(node)
    except (KeyboardInterrupt, ExternalShutdownException):
        pass
    finally:
        node.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
