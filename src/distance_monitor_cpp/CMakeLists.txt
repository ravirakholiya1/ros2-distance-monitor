cmake_minimum_required(VERSION 3.8)
project(distance_monitor_cpp)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(std_msgs REQUIRED)
find_package(std_srvs REQUIRED)

add_executable(distance_sensor_cpp src/distance_sensor.cpp)
ament_target_dependencies(distance_sensor_cpp rclcpp std_msgs)

add_executable(distance_filter_cpp src/distance_filter.cpp)
ament_target_dependencies(distance_filter_cpp rclcpp std_msgs std_srvs)

install(TARGETS
  distance_sensor_cpp
  distance_filter_cpp
  DESTINATION lib/${PROJECT_NAME})

ament_package()
