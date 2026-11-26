#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import BatteryState

class BatteryPublisher(Node):
    def __init__(self):
        super().__init__('battery_publisher')
        if not self.has_parameter('use_sim_time'):
            self.declare_parameter('use_sim_time', True)
        self.publisher_ = self.create_publisher(BatteryState, '/battery/status', 10)
        self.timer = self.create_timer(1.0, self.publish_battery_status)
        self.battery_percentage = 100.0

    def publish_battery_status(self):
        msg = BatteryState()
        msg.header.stamp = self.get_clock().now().to_msg()
        msg.header.frame_id = 'base_link'

        self.battery_percentage -= 0.2
        if self.battery_percentage < 0.0:
            self.battery_percentage = 100.0

        msg.percentage = self.battery_percentage / 100.0
        msg.voltage = 12.0
        msg.power_supply_status = BatteryState.POWER_SUPPLY_STATUS_DISCHARGING

        self.publisher_.publish(msg)
        self.get_logger().info(f'Batarya seviyesi: {msg.percentage * 100:.2f}%')

def main(args=None):
    rclpy.init(args=args)
    node = BatteryPublisher()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()