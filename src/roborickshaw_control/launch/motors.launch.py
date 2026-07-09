from launch import LaunchDescription
from launch_ros.actions import Node


def generate_launch_description():
    return LaunchDescription([
        Node(
            package='roborickshaw_control',
            executable='motor_controller',
            name='motor_controller',
            parameters=[{
                'left_forward_pin': 17,
                'left_backward_pin': 27,
                'left_pwm_pin': 12,
                'right_forward_pin': 23,
                'right_backward_pin': 24,
                'right_pwm_pin': 13,
            }],
            output='screen',
        ),
    ])
