#!/usr/bin/env python3
"""
Devotics Arm V1 — Real-Time MoveIt 2 to ESP32 Physical Hardware Bridge

Subscribes to `/joint_states` (published by MoveIt 2 / ros2_control or
joint_state_publisher_gui), converts the 5 arm joint angles + gripper state
into calibrated servo angles (degrees), and streams `J1 <deg>\n` .. `J6 <deg>\n`
commands to the ESP32 over Wi-Fi TCP (`socket://192.168.18.37:8888`) or USB Serial.
"""

import argparse
import math
import os
import time
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import JointState
import serial
from ament_index_python.packages import get_package_share_directory
import yaml


class DevoticsV1ESP32Bridge(Node):
    def __init__(self, port_override=None, dry_run=False, run_self_test=False):
        super().__init__('devotics_v1_esp32_bridge')
        self.dry_run = dry_run

        # Load default YAML calibration file from package share
        pkg_share = get_package_share_directory('devotics_arm_moveit_config')
        calib_path = os.path.join(pkg_share, 'config', 'esp32_calibration.yaml')
        with open(calib_path, 'r', encoding='utf-8') as fp:
            raw_cfg = yaml.safe_load(fp)['devotics_v1_esp32_bridge']['ros__parameters']

        self.serial_port = port_override or raw_cfg.get(
            'serial_port', 'socket://192.168.18.89:8888'
        )
        self.baud_rate = int(raw_cfg.get('baud_rate', 115200))
        self.rate_hz = float(raw_cfg.get('update_rate_hz', 25.0))

        self.joint_cfg = {
            f'joint_{i}': raw_cfg[f'joint_{i}'] for i in range(1, 6)
        }
        self.gripper_cfg = raw_cfg['gripper']

        # Latest joint states (radians / meters)
        self.latest_positions = {
            'joint_1': 0.0,
            'joint_2': 0.0,
            'joint_3': 0.0,
            'joint_4': 0.0,
            'joint_5': 0.0,
            'gripper_left_finger_joint': 0.0,
        }
        self.last_sent_deg = {}
        self.received_first_joint_state = False

        # Open Serial or TCP Socket connection
        self.ser = None
        if not self.dry_run:
            self.connect_esp32()
        else:
            self.get_logger().info(
                'Running in --dry-run mode (printing commands without serial port)'
            )

        if run_self_test:
            self.execute_hardware_self_test()

        self.sub = self.create_subscription(
            JointState,
            '/joint_states',
            self.joint_state_callback,
            10,
        )
        self.timer = self.create_timer(1.0 / self.rate_hz, self.stream_to_esp32)
        self.get_logger().info(
            'Listening to /joint_states... Move the arm in RViz or run pick_and_place.py!'
        )

    def connect_esp32(self):
        try:
            self.get_logger().info(
                f'Connecting to ESP32 on {self.serial_port} @ {self.baud_rate}...'
            )
            if self.serial_port.startswith('socket://'):
                self.ser = serial.serial_for_url(self.serial_port, timeout=2.0)
            else:
                self.ser = serial.Serial(self.serial_port, self.baud_rate, timeout=2.0)
            self.get_logger().info(f'Connected to ESP32 on {self.serial_port}!')
        except Exception as exc:
            self.get_logger().warn(
                f'Could not open {self.serial_port}: {exc}. '
                'Running in preview mode.'
            )
            self.ser = None

    def send_raw(self, cmd: str):
        if self.ser and self.ser.is_open:
            try:
                self.ser.write(cmd.encode('utf-8'))
                time.sleep(0.005)
            except Exception as exc:
                self.get_logger().error(f'Write error: {exc}')

    def execute_hardware_self_test(self):
        """Sweeps J1..J6 gently so the user can immediately verify physical movement."""
        self.get_logger().info('Running physical servo wiggle test on J1..J6...')
        for step_label, angle in [('Center 90°', 90), ('Test 105°', 105), ('Test 75°', 75), ('Home 90°', 90)]:
            self.get_logger().info(f'  -> {step_label}')
            for j_idx in range(1, 7):
                self.send_raw(f'J{j_idx} {angle}\n')
            time.sleep(1.0)
        self.get_logger().info('Self-test complete! Now mirroring /joint_states.')

    def joint_state_callback(self, msg: JointState):
        if not self.received_first_joint_state:
            self.received_first_joint_state = True
            self.get_logger().info('First /joint_states message received from ROS 2!')
        for name, pos in zip(msg.name, msg.position):
            if name in self.latest_positions:
                self.latest_positions[name] = float(pos)

    def rad_to_deg(self, joint_name: str, rad: float) -> int:
        cfg = self.joint_cfg[joint_name]
        deg = cfg['servo_home'] + cfg['direction'] * math.degrees(rad) + cfg['offset_deg']
        clamped = max(int(cfg['servo_min']), min(int(cfg['servo_max']), int(round(deg))))
        return clamped

    def gripper_to_deg(self, meters: float) -> int:
        closed_m = -0.004
        open_m = 0.012
        closed_deg = float(self.gripper_cfg['closed_deg'])
        neutral_deg = float(self.gripper_cfg['neutral_deg'])
        open_deg = float(self.gripper_cfg['open_deg'])
        if meters <= 0.0:
            ratio = max(0.0, min(1.0, (meters - closed_m) / (0.0 - closed_m)))
            return int(round(closed_deg + ratio * (neutral_deg - closed_deg)))
        ratio = max(0.0, min(1.0, meters / open_m))
        return int(round(neutral_deg + ratio * (open_deg - neutral_deg)))

    def stream_to_esp32(self):
        target_map = {
            'J1': self.rad_to_deg('joint_1', self.latest_positions['joint_1']),
            'J2': self.rad_to_deg('joint_2', self.latest_positions['joint_2']),
            'J3': self.rad_to_deg('joint_3', self.latest_positions['joint_3']),
            'J4': self.rad_to_deg('joint_4', self.latest_positions['joint_4']),
            'J5': self.rad_to_deg('joint_5', self.latest_positions['joint_5']),
            'J6': self.gripper_to_deg(self.latest_positions['gripper_left_finger_joint']),
        }

        changed_cmds = []
        for servo_id, deg_val in target_map.items():
            if self.last_sent_deg.get(servo_id) != deg_val:
                self.last_sent_deg[servo_id] = deg_val
                cmd = f'{servo_id} {deg_val}\n'
                self.send_raw(cmd)
                changed_cmds.append(f'{servo_id}:{deg_val}°')
                # Also send J4 for 4-DOF firmware compatibility when gripper (J6) moves
                if servo_id == 'J6':
                    pass

        if changed_cmds:
            self.get_logger().info('ESP32 TX -> ' + ' | '.join(changed_cmds))


def main(args=None):
    parser = argparse.ArgumentParser(description='Devotics Arm V1 ESP32 Hardware Bridge')
    parser.add_argument(
        '--port',
        type=str,
        default=None,
        help='Serial port or Wi-Fi URL (default: socket://192.168.18.37:8888)',
    )
    parser.add_argument(
        '--home',
        action='store_true',
        help='Set all 6 servos (J1..J6) to 90 degrees (neutral) and exit',
    )
    parser.add_argument(
        '--test',
        action='store_true',
        help='Run a quick physical wiggle test (90 -> 105 -> 75 -> 90 deg) on startup',
    )
    parser.add_argument(
        '--dry-run',
        action='store_true',
        help='Print servo angle packets without opening serial port',
    )
    parsed_args, ros_args = parser.parse_known_args()

    rclpy.init(args=ros_args)
    node = DevoticsV1ESP32Bridge(
        port_override=parsed_args.port,
        dry_run=parsed_args.dry_run,
        run_self_test=parsed_args.test,
    )
    if parsed_args.home:
        node.get_logger().info('Setting all 6 servos (J1..J6) to calibrated HOME...')
        for i in range(1, 6):
            cfg = node.joint_cfg[f'joint_{i}']
            home_deg = int(round(cfg['servo_home'] + cfg['offset_deg']))
            home_deg = max(int(cfg['servo_min']), min(int(cfg['servo_max']), home_deg))
            node.send_raw(f"{cfg['servo_id']} {home_deg}\n")
        node.send_raw(f"J6 {int(node.gripper_cfg['neutral_deg'])}\n")
        time.sleep(0.5)
        node.destroy_node()
        rclpy.shutdown()
        return
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
