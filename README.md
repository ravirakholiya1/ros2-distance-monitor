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
