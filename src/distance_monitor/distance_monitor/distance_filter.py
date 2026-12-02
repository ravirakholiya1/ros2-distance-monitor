import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32


class DistanceFilter(Node):
    """Smooths the raw distance with a 1D Kalman filter and warns if an object is too close."""

    def __init__(self):
        super().__init__('distance_filter')
        self.declare_parameter('warn_distance', 4.0)
        self.sub = self.create_subscription(Float32, 'distance_raw', self.callback, 10)
        self.pub = self.create_publisher(Float32, 'distance_filtered', 10)
        self.x = None   # estimated distance
        self.P = 1.0    # estimate uncertainty
        self.Q = 0.05   # process noise
        self.R = 0.25   # measurement noise (0.5 m std)

    def callback(self, msg):
        z = msg.data
        if self.x is None:
            self.x = z
        # Predict
        self.P += self.Q
        # Update
        K = self.P / (self.P + self.R)
        self.x += K * (z - self.x)
        self.P *= (1.0 - K)

        self.pub.publish(Float32(data=self.x))
        warn = self.get_parameter('warn_distance').value
        if self.x < warn:
            self.get_logger().warn(f'Object close: {self.x:.2f} m')
        else:
            self.get_logger().info(f'raw {z:.2f} m -> filtered {self.x:.2f} m')


def main():
    rclpy.init()
    node = DistanceFilter()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.try_shutdown()