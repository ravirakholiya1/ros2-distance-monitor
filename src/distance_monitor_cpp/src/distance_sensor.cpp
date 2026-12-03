// Simulated noisy distance sensor (e.g. radar) publishing at 10 Hz.
#include <chrono>
#include <cmath>
#include <memory>
#include <random>

#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/float32.hpp"

using namespace std::chrono_literals;

class DistanceSensor : public rclcpp::Node
{
public:
  DistanceSensor()
  : Node("distance_sensor_cpp"), gen_(std::random_device{}()), noise_(0.0, 0.5)
  {
    pub_ = create_publisher<std_msgs::msg::Float32>("distance_raw", 10);
    timer_ = create_wall_timer(100ms, std::bind(&DistanceSensor::tick, this));
  }

private:
  void tick()
  {
    t_ += 0.1;
    const double true_distance = 10.0 + 8.0 * std::sin(0.2 * t_);  // object moves between 2 m and 18 m
    std_msgs::msg::Float32 msg;
    msg.data = static_cast<float>(true_distance + noise_(gen_));   // add sensor noise
    pub_->publish(msg);
    RCLCPP_INFO(get_logger(), "raw distance: %.2f m", msg.data);
  }

  std::mt19937 gen_;
  std::normal_distribution<double> noise_;
  double t_{0.0};
  rclcpp::Publisher<std_msgs::msg::Float32>::SharedPtr pub_;
  rclcpp::TimerBase::SharedPtr timer_;
};

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<DistanceSensor>());
  rclcpp::shutdown();
  return 0;
}
