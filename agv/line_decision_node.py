#!/usr/bin/env python3

import rclpy
from rclpy.node import Node

from std_msgs.msg import Int16
from std_msgs.msg import Int8MultiArray
from std_msgs.msg import String


class LineDecisionNode(Node):

    def __init__(self):
        super().__init__('line_decision_node')

        # ---------------- PARAMETERS ----------------
        self.declare_parameter('error_threshold', 200)

        self.error_threshold = self.get_parameter(
            'error_threshold'
        ).value

        # ---------------- STATE ----------------
        self.line_error = 0
        self.left_detected = 0
        self.right_detected = 0

        # ---------------- SUBSCRIBERS ----------------
        self.create_subscription(
            Int16,
            '/line_sensor/error',
            self.error_callback,
            10
        )

        self.create_subscription(
            Int8MultiArray,
            '/line_sensor/state',
            self.state_callback,
            10
        )

        # ---------------- PUBLISHER ----------------
        self.decision_pub = self.create_publisher(
            String,
            '/line_follower/decision',
            10
        )

        # Timer for decision making
        self.timer = self.create_timer(
            0.02,   # 50 Hz
            self.make_decision
        )

        self.get_logger().info('Line decision node started')

    # ------------------------------------------------
    def error_callback(self, msg):
        self.line_error = msg.data

    def state_callback(self, msg):
        if len(msg.data) >= 2:
            self.left_detected = msg.data[0]
            self.right_detected = msg.data[1]

    # ------------------------------------------------
    def make_decision(self):
        decision = "STRAIGHT"

        # Priority: digital edge detection
        if self.left_detected and not self.right_detected:
            decision = "LEFT"

        elif self.right_detected and not self.left_detected:
            decision = "RIGHT"

        else:
            # Fallback to analog error
            if self.line_error > self.error_threshold:
                decision = "RIGHT"
            elif self.line_error < -self.error_threshold:
                decision = "LEFT"
            else:
                decision = "STRAIGHT"

        msg = String()
        msg.data = decision
        self.decision_pub.publish(msg)


def main(args=None):
    rclpy.init(args=args)
    node = LineDecisionNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()

