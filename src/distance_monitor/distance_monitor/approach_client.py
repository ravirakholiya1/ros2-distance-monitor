"""Action client: sends an ApproachObject goal and optionally cancels it after a delay."""
import sys

import rclpy
from rclpy.action import ActionClient
from rclpy.node import Node

from distance_monitor_interfaces.action import ApproachObject


class ApproachClient(Node):
    def __init__(self):
        super().__init__('approach_object_client')
        self._client = ActionClient(self, ApproachObject, 'approach_object')

    def run(self, target, cancel_after):
        self._client.wait_for_server()
        goal = ApproachObject.Goal()
        goal.target_distance = target
        send_future = self._client.send_goal_async(
            goal, feedback_callback=lambda fb: self.get_logger().info(
                f'feedback: {fb.feedback.current_distance:.2f} m'))
        rclpy.spin_until_future_complete(self, send_future)
        handle = send_future.result()
        if not handle.accepted:
            self.get_logger().warn('Goal rejected')
            return
        self.get_logger().info(f'Goal accepted: approach to {target:.2f} m')
        if cancel_after > 0:
            rclpy.spin_until_future_complete(self, rclpy.task.Future(), timeout_sec=cancel_after)
            self.get_logger().info('Sending cancel request...')
            cancel_future = handle.cancel_goal_async()
            rclpy.spin_until_future_complete(self, cancel_future)
        result_future = handle.get_result_async()
        rclpy.spin_until_future_complete(self, result_future)
        res = result_future.result()
        self.get_logger().info(
            f'Finished with status {res.status}: success={res.result.success}, '
            f'final_distance={res.result.final_distance:.2f} m')


def main():
    rclpy.init()
    target = float(sys.argv[1]) if len(sys.argv) > 1 else 2.0
    cancel_after = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
    node = ApproachClient()
    node.run(target, cancel_after)
    node.destroy_node()
    rclpy.try_shutdown()
