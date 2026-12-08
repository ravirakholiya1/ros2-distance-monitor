# ROS 2 Distance Monitor (Kalman Filter)

A small ROS 2 (Jazzy) project with two Python nodes:

- **distance_sensor** – simulates a noisy distance sensor (e.g. radar) and publishes `/distance_raw` at 10 Hz
- **distance_filter** – subscribes to `/distance_raw`, smooths the signal with a 1D Kalman filter, publishes `/distance_filtered` and logs a warning when the object is closer than a configurable threshold (`warn_distance`, default 4 m)

## Run (Docker)

```bash
docker run -it --name ros2 -v "$PWD":/ws -w /ws ros:jazzy bash
source /opt/ros/jazzy/setup.bash
colcon build && source install/setup.bash
ros2 run distance_monitor distance_sensor
# second terminal: docker exec -it ros2 bash
ros2 run distance_monitor distance_filter
```

Change the warning threshold:

```bash
ros2 run distance_monitor distance_filter --ros-args -p warn_distance:=6.0
```

## Concepts used
ROS 2 nodes, publishers/subscribers, topics, parameters, colcon build, Docker, 1D Kalman filter (predict/update)

## C++ version (rclcpp) – package `distance_monitor_cpp`
The same system implemented in **C++ with rclcpp**, plus a **ROS 2 service**:
- `distance_sensor_cpp` – publisher with `create_wall_timer` at 10 Hz
- `distance_filter_cpp` – subscriber, 1D Kalman filter, publisher, parameter `warn_distance`
- Service `/reset_filter` (`std_srvs/srv/Trigger`) resets the Kalman filter

```bash
colcon build && source install/setup.bash
ros2 run distance_monitor_cpp distance_sensor_cpp
ros2 run distance_monitor_cpp distance_filter_cpp
ros2 service call /reset_filter std_srvs/srv/Trigger
ros2 param set /distance_filter_cpp warn_distance 6.0
```

## ROS 2 action – robot skill `approach_object`
- Interface package `distance_monitor_interfaces` with `ApproachObject.action` (goal: target distance · feedback: current distance · result: success + final distance)
- **Action server** with feedback, **cancellation** and **goal rejection** below a 0.3 m safety distance (MultiThreadedExecutor + ReentrantCallbackGroup)
- **Action client** that sends a goal and can cancel it after a delay

```bash
ros2 run distance_monitor approach_server
ros2 run distance_monitor approach_client 5.0 2   # target 5 m, cancel after 2 s
```

Tested: goal reached (SUCCEEDED), goal below safety distance (rejected), goal cancelled (status 5 = CANCELED).
