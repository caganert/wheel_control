import rclpy
from rclpy.node import Node
from example_interfaces.msg import Int32


class WheelFrontLeftInfoNode(Node):
    def __init__(self):
        super().__init__("wheel_front_left_info")

        self._speed = 0
        self._angle = 0

        self.create_subscription(
            Int32,
            "/wheel_front_left_speed",
            self._speed_callback,
            10,
        )
        self.create_subscription(
            Int32,
            "/wheel_front_left_angle",
            self._angle_callback,
            10,
        )

    def _speed_callback(self, msg):
        if msg.data != self._speed:
            self._speed = msg.data
            self._log_state()

    def _angle_callback(self, msg):
        if msg.data != self._angle:
            self._angle = msg.data
            self._log_state()

    def _log_state(self) -> None:
        self.get_logger().info(f"Speed: {self._speed} | Angle: {self._angle}")


def main(args=None):
    rclpy.init(args=args)
    node = WheelFrontLeftInfoNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()