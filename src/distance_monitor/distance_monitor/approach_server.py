"""ROS 2 action server: robot skill 'approach object'.

The robot drives towards an object until it reaches the requested target distance.
It publishes feedback (current distance), can be cancelled, and rejects unsafe goals.
"""
import time

import rclpy
from rclpy.action import ActionServer, CancelResponse, GoalResponse
from rclpy.callback_groups import ReentrantCallbackGroup
from rclpy.executors import MultiThreadedExecutor
from rclpy.node import Node

from distance_monitor_interfaces.action import ApproachObject

SAFETY_DISTANCE = 0.3  # [m] goals closer than this are rejected


class ApproachServer(Node):
    def __init__(self):
        super().__init__('approach_object_server')
        self.declare_parameter('speed', 0.5)  # [m/s]
        self.distance = 10.0                  # simulated current distance to the object [m]
        self._server = ActionServer(
            self, ApproachObject, 'approach_object',
            execute_callback=self.execute,
            goal_callback=self.on_goal,
            cancel_callback=self.on_cancel,
            callback_group=ReentrantCallbackGroup())
        self.get_logger().info('Action server /approach_object ready')

    def on_goal(self, goal_request):
        if goal_request.target_distance < SAFETY_DISTANCE:
            self.get_logger().warn(
                f'Rejected goal {goal_request.target_distance:.2f} m: below safety distance {SAFETY_DISTANCE} m')
            return GoalResponse.REJECT
        self.get_logger().info(f'Accepted goal: approach to {goal_request.target_distance:.2f} m')
        return GoalResponse.ACCEPT

    def on_cancel(self, goal_handle):
        self.get_logger().info('Cancel requested')
        return CancelResponse.ACCEPT

    def execute(self, goal_handle):
        target = goal_handle.request.target_distance
        speed = self.get_parameter('speed').value
        dt = 0.1
        feedback = ApproachObject.Feedback()

        while abs(self.distance - target) > 1e-3:
            if goal_handle.is_cancel_requested:
                goal_handle.canceled()
                self.get_logger().info(f'Goal canceled at {self.distance:.2f} m')
                return self._result(False)
            step = min(speed * dt, abs(target - self.distance))
            self.distance += step if target > self.distance else -step
            feedback.current_distance = float(self.distance)
            goal_handle.publish_feedback(feedback)
            time.sleep(dt)

        goal_handle.succeed()
        self.get_logger().info(f'Goal reached: {self.distance:.2f} m')
        return self._result(True)

    def _result(self, success):
        result = ApproachObject.Result()
        result.success = success
        result.final_distance = float(self.distance)
        return result


def main():
    rclpy.init()
    node = ApproachServer()
    executor = MultiThreadedExecutor()
    executor.add_node(node)
    try:
        executor.spin()
    except KeyboardInterrupt:
        pass
    node.destroy_node()
    rclpy.try_shutdown()
