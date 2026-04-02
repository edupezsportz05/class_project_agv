#!/usr/bin/env python3

import rclpy
from rclpy.node import Node
import serial
import threading

from std_msgs.msg import Int16
from std_msgs.msg import Int8MultiArray
from std_msgs.msg import Int32MultiArray


class ArduinoSerialNode(Node):

    def __init__(self):
        super().__init__('arduino_serial_node')

        # ---------------- PARAMETERS ----------------
        self.declare_parameter('port', '/dev/ttyACM0')
        self.declare_parameter('baudrate', 115200)

        port = self.get_parameter('port').value
        baudrate = self.get_parameter('baudrate').value

        # ---------------- PUBLISHERS ----------------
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

        self.encoder_pub = self.create_publisher(
            Int32MultiArray,
            '/wheel/encoders',
            10
        )

        # ---------------- SERIAL ----------------
        try:
            self.serial = serial.Serial(port, baudrate, timeout=1)
            self.get_logger().info(f'Connected to Arduino on {port}')
        except Exception as e:
            self.get_logger().fatal(f'Failed to open serial port: {e}')
            raise e

        # Start serial thread
        self.thread = threading.Thread(target=self.read_serial)
        self.thread.daemon = True
        self.thread.start()

    # ------------------------------------------------
    def read_serial(self):
        buffer = ""

        while rclpy.ok():
            try:
                line = self.serial.readline().decode('utf-8').strip()

                if not line:
                    continue

                # Expect format: <ERR:-120,L:0,R:1,LT:1234,RT:1250>
                if line.startswith('<') and line.endswith('>'):
                    self.parse_and_publish(line[1:-1])

            except Exception as e:
                self.get_logger().error(f'Serial read error: {e}')

    # ------------------------------------------------
    def parse_and_publish(self, data):
        try:
            fields = data.split(',')

            parsed = {}
            for f in fields:
                key, val = f.split(':')
                parsed[key] = int(val)

            # ---------- Publish line error ----------
            err_msg = Int16()
            err_msg.data = parsed.get('ERR', 0)
            self.error_pub.publish(err_msg)

            # ---------- Publish sensor state ----------
            state_msg = Int8MultiArray()
            state_msg.data = [
                parsed.get('L', 0),
                parsed.get('R', 0)
            ]
            self.state_pub.publish(state_msg)

            # ---------- Publish encoders ----------
            enc_msg = Int32MultiArray()
            enc_msg.data = [
                parsed.get('LT', 0),
                parsed.get('RT', 0)
            ]
            self.encoder_pub.publish(enc_msg)

        except Exception as e:
            self.get_logger().warn(f'Parsing failed: {data} | {e}')


def main(args=None):
    rclpy.init(args=args)
    node = ArduinoSerialNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()


if __name__ == '__main__':
    main()

