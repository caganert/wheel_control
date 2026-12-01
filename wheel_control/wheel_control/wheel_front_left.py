import sys
import termios
import threading
import tty

import rclpy
from rclpy.node import Node
from example_interfaces.msg import Int32


class WheelFrontLeftNode(Node):
    def __init__(self) -> None:
        super().__init__("wheel_front_left")

        self.speed_pub = self.create_publisher(Int32, "/wheel_front_left_speed", 10)
        self.angle_pub = self.create_publisher(Int32, "/wheel_front_left_angle", 10)

        self._lock = threading.Lock()
        self._speed = 0
        self._angle = 0
        self._running = True

        self._settings = termios.tcgetattr(sys.stdin)
        self._key_thread = threading.Thread(target=self._read_keys, daemon=True)
        self._key_thread.start()

        self.create_timer(0.05, self._publish_state)

    @staticmethod
    def _clamp(value: int, min_val: int, max_val: int) -> int:
        return max(min_val, min(max_val, value))

    def _read_keys(self) -> None:
        try:
            tty.setcbreak(sys.stdin.fileno())
            while self._running and rclpy.ok():
                key = sys.stdin.read(1)
                if not key:
                    break

                with self._lock:
                    if key == "w":
                        self._speed = self._clamp(self._speed + 4, -32, 64)
                    elif key == "s":
                        self._speed = self._clamp(self._speed - 4, -32, 64)
                    elif key == "a":
                        self._angle = self._clamp(self._angle + 5, -90, 90)
                    elif key == "d":
                        self._angle = self._clamp(self._angle - 5, -90, 90)
                    elif key == "\x03":  # Ctrl+C
                        self._running = False
                        break
        finally:
            self._restore_terminal()

    def _publish_state(self) -> None:
        with self._lock:
            speed_val = self._speed
            angle_val = self._angle

        speed_msg = Int32()
        speed_msg.data = speed_val
        self.speed_pub.publish(speed_msg)

        angle_msg = Int32()
        angle_msg.data = angle_val
        self.angle_pub.publish(angle_msg)

    def _restore_terminal(self) -> None:
        try:
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, self._settings)
        except Exception:
            pass

    def destroy_node(self) -> bool:
        self._running = False
        self._restore_terminal()
        return super().destroy_node()


def main(args=None) -> None:
    rclpy.init(args=args)
    node = WheelFrontLeftNode()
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
