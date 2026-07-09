#!/usr/bin/env python3
"""
RoboRickshaw Motor Controller Node
cmd_vel -> L298N GPIO PWM
"""
import rclpy
from rclpy.node import Node
from geometry_msgs.msg import Twist

# Pi meeda matrame GPIO untundi - Lenovo meeda fake mode
try:
    from gpiozero import PWMOutputDevice, DigitalOutputDevice
    GPIO_AVAILABLE = True
except ImportError:
    GPIO_AVAILABLE = False


class MotorController(Node):
    def __init__(self):
        super().__init__('motor_controller')

        # GPIO pins - wiring batti marchali (BCM numbering)
        self.declare_parameter('left_forward_pin', 17)
        self.declare_parameter('left_backward_pin', 27)
        self.declare_parameter('left_pwm_pin', 12)
        self.declare_parameter('right_forward_pin', 23)
        self.declare_parameter('right_backward_pin', 24)
        self.declare_parameter('right_pwm_pin', 13)
        self.declare_parameter('max_speed', 1.0)

        if GPIO_AVAILABLE:
            self.left_fwd = DigitalOutputDevice(
                self.get_parameter('left_forward_pin').value)
            self.left_bwd = DigitalOutputDevice(
                self.get_parameter('left_backward_pin').value)
            self.left_pwm = PWMOutputDevice(
                self.get_parameter('left_pwm_pin').value)
            self.right_fwd = DigitalOutputDevice(
                self.get_parameter('right_forward_pin').value)
            self.right_bwd = DigitalOutputDevice(
                self.get_parameter('right_backward_pin').value)
            self.right_pwm = PWMOutputDevice(
                self.get_parameter('right_pwm_pin').value)
            self.get_logger().info('GPIO mode: REAL (Pi)')
        else:
            self.get_logger().warn('GPIO mode: FAKE (testing on laptop)')

        self.subscription = self.create_subscription(
            Twist, 'cmd_vel', self.cmd_vel_callback, 10)

        self.get_logger().info('Motor Controller ready! Listening to /cmd_vel')

    def cmd_vel_callback(self, msg):
        linear = msg.linear.x
        angular = msg.angular.z

        # Differential drive formula
        left_speed = linear - angular
        right_speed = linear + angular

        # -1.0 to 1.0 madhya clamp
        left_speed = max(min(left_speed, 1.0), -1.0)
        right_speed = max(min(right_speed, 1.0), -1.0)

        self.get_logger().info(
            f'cmd: lin={linear:.2f} ang={angular:.2f} -> '
            f'L={left_speed:.2f} R={right_speed:.2f}')

        if GPIO_AVAILABLE:
            self.set_motor(self.left_fwd, self.left_bwd,
                           self.left_pwm, left_speed)
            self.set_motor(self.right_fwd, self.right_bwd,
                           self.right_pwm, right_speed)

    def set_motor(self, fwd, bwd, pwm, speed):
        if speed > 0:
            fwd.on()
            bwd.off()
        elif speed < 0:
            fwd.off()
            bwd.on()
        else:
            fwd.off()
            bwd.off()
        pwm.value = abs(speed)

    def stop_motors(self):
        if GPIO_AVAILABLE:
            self.left_pwm.value = 0
            self.right_pwm.value = 0
            self.left_fwd.off()
            self.left_bwd.off()
            self.right_fwd.off()
            self.right_bwd.off()


def main(args=None):
    rclpy.init(args=args)
    node = MotorController()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.stop_motors()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
