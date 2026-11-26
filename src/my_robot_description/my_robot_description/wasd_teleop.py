import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist
import sys
import termios
import tty
import select
import os

class TeleopNode(Node):
    def __init__(self):
        super().__init__('wasd_teleop_node')

        if not sys.stdin.isatty():
            self.get_logger().error("Bu teleop düğümü sadece bir terminalde doğrudan çalıştırılmalıdır.")
            sys.exit(1)

        self.settings = termios.tcgetattr(sys.stdin)

        self.declare_parameter('linear_speed', 0.4)
        self.declare_parameter('angular_speed', 0.4)
        self.declare_parameter('cmd_vel_topic', '/diff_drive_controller/cmd_vel_unstamped')

        self.linear_speed = self.get_parameter('linear_speed').value
        self.angular_speed = self.get_parameter('angular_speed').value
        topic = self.get_parameter('cmd_vel_topic').value

        self.publisher_ = self.create_publisher(Twist, topic, 10)

        self.move_bindings = {
            'w': (1.0, 0.0),
            's': (-1.0, 0.0),
            'a': (0.0, 1.0),
            'd': (0.0, -1.0),
            ' ': (0.0, 0.0),
            'x': (0.0, 0.0),
        }

        self.print_instructions()

    def print_instructions(self):
        print(f"""
        === WASD Robot Kontrolü ===
        W: İleri   S: Geri
        A: Sol     D: Sağ
        Space/X: Dur
        CTRL+C: Çıkış

        Hız Ayarları:
        Lineer: {self.linear_speed} m/s
        Açısal: {self.angular_speed} rad/s
        ============================
        """)

    def get_key(self):
        tty.setraw(sys.stdin.fileno())
        rlist, _, _ = select.select([sys.stdin], [], [], 0.1)
        if rlist:
            key = sys.stdin.read(1)
        else:
            key = ''
        termios.tcsetattr(sys.stdin, termios.TCSADRAIN, self.settings)
        return key

    def run(self):
        try:
            while rclpy.ok():
                key = self.get_key()
                if key in self.move_bindings:
                    linear, angular = self.move_bindings[key]
                    twist = Twist()
                    twist.linear.x = linear * self.linear_speed
                    twist.angular.z = angular * self.angular_speed
                    self.publisher_.publish(twist)
                elif key == '\x03':
                    break
        except Exception as e:
            self.get_logger().error(f'Hata: {str(e)}')
        finally:
            twist = Twist()
            self.publisher_.publish(twist)
            termios.tcsetattr(sys.stdin, termios.TCSADRAIN, self.settings)
            self.get_logger().info("Teleop sonlandırıldı")

def main(args=None):
    rclpy.init(args=args)
    node = TeleopNode()
    node.run()
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
