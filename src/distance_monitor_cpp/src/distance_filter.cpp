// Subscribes to /distance_raw, smooths it with a 1D Kalman filter, publishes /distance_filtered,
// warns if an object is closer than the parameter warn_distance and offers a /reset_filter service.
#include <functional>
#include <memory>

#include "rclcpp/rclcpp.hpp"
#include "std_msgs/msg/float32.hpp"
#include "std_srvs/srv/trigger.hpp"

using std::placeholders::_1;
using std::placeholders::_2;

class DistanceFilter : public rclcpp::Node
{
public:
  DistanceFilter()
  : Node("distance_filter_cpp")
  {
    declare_parameter("warn_distance", 4.0);
    sub_ = create_subscription<std_msgs::msg::Float32>(
      "distance_raw", 10, std::bind(&DistanceFilter::on_measurement, this, _1));
    pub_ = create_publisher<std_msgs::msg::Float32>("distance_filtered", 10);
    reset_srv_ = create_service<std_srvs::srv::Trigger>(
      "reset_filter", std::bind(&DistanceFilter::on_reset, this, _1, _2));
  }

private:
  void on_measurement(const std_msgs::msg::Float32::SharedPtr msg)
  {
    const double z = msg->data;
    if (!initialized_) {
      x_ = z;
      P_ = 1.0;
      initialized_ = true;
    }
    // Predict
    P_ += Q_;
    // Update
    const double K = P_ / (P_ + R_);
    x_ += K * (z - x_);
    P_ *= (1.0 - K);

    std_msgs::msg::Float32 out;
    out.data = static_cast<float>(x_);
    pub_->publish(out);

    const double warn = get_parameter("warn_distance").as_double();
    if (x_ < warn) {
      RCLCPP_WARN(get_logger(), "Object close: %.2f m", x_);
    } else {
      RCLCPP_INFO(get_logger(), "raw %.2f m -> filtered %.2f m", z, x_);
    }
  }

  void on_reset(
    const std::shared_ptr<std_srvs::srv::Trigger::Request>,
    std::shared_ptr<std_srvs::srv::Trigger::Response> response)
  {
    initialized_ = false;
    response->success = true;
    response->message = "Kalman filter reset";
    RCLCPP_INFO(get_logger(), "Filter reset via service call");
  }

  double x_{0.0};          // estimated distance
  double P_{1.0};          // estimate uncertainty
  const double Q_{0.05};   // process noise
  const double R_{0.25};   // measurement noise (0.5 m std)
  bool initialized_{false};

  rclcpp::Subscription<std_msgs::msg::Float32>::SharedPtr sub_;
  rclcpp::Publisher<std_msgs::msg::Float32>::SharedPtr pub_;
  rclcpp::Service<std_srvs::srv::Trigger>::SharedPtr reset_srv_;
};

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<DistanceFilter>());
  rclcpp::shutdown();
  return 0;
}
