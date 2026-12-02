import math
import random

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32


class DistanceSensor(Node):
    """Simulates a noisy distance sensor (e.g. radar) at 10 Hz."""

    def __init__(self):
        super().__init__('distance_sensor')
        self.pub = self.create_publisher(Float32, 'distance_raw', 10)
        self.t = 0.0
        self.timer = self.create_timer(0.1, self.tick)  # 10 Hz

    def tick(self):
        self.t += 0.1
        true_distance = 10.0 + 8.0 * math.sin(0.2 * self.t)  # object moves between 2 m and 18 m
        measured = true_distance + random.gauss(0.0, 0.5)    # sensor noise
        self.pub.publish(Float32(data=measured))
        self.get_logger().info(f'raw distance: {measured:.2f} m')


def main():
    rclpy.init()
    node = DistanceSensor()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.try_shutdown()