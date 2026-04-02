#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
from std_msgs.msg import Int16, Int8MultiArray


class FakeArduinoNode(Node):

    def __init__(self):
        super().__init__('fake_arduino_node')

        self.error_pub = self.create_publisher(
            Int16,
            '/line_sensor/error',
            10
        )

        self.state_pub = self.create_publisher(
            Int8MultiArray,
            '/line_sensor/state',
            10
        )

        self.timer = self.create_timer(0.1, self.publish_fake_data)
        self.step = 0

    def publish_fake_data(self):
        err = Int16()
        state = Int8MultiArray()

        # Simulated behavior
        if self.step < 20:
            err.data = -300
            state.data = [1, 0]  # LEFT
        elif self.step < 40:
            err.data = 0
            state.data = [0, 0]  # STRAIGHT
        else:
            err.data = 400
            state.data = [0, 1]  # RIGHT

        self.error_pub.publish(err)
        self.state_pub.publish(state)

        self.step = (self.step + 1) % 60


def main(args=None):
    rclpy.init(args=args)
    node = FakeArduinoNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()

