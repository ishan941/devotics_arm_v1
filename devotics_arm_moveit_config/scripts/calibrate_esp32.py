#!/usr/bin/env python3
"""
Devotics Arm V1 — Interactive ESP32 Joint Direction & Home Offset Calibrator

Moves each physical joint one-by-one over Wi-Fi / USB Serial so you can:
  1. Align each joint's HOME (0 rad in ROS) with `offset_deg`.
  2. Verify whether positive (+) ROS motion matches RViz or needs `direction` flipped (1 <-> -1).
  3. Test Gripper OPEN and CLOSED angles.
  4. Save the calibrated values directly into `esp32_calibration.yaml`.
"""

import argparse
import os
import time
import serial
import yaml
from ament_index_python.packages import get_package_share_directory

SOURCE_CALIB_PATH = (
    '/home/ishan/devotics_arm_v1_ws/src/devotics_arm_v1/'
    'devotics_arm_moveit_config/config/esp32_calibration.yaml'
)

JOINT_DESCRIPTIONS = {
    'joint_1': (
        'Base Yaw (J1)',
        'With +25° ROS command, the base should rotate COUNTER-CLOCKWISE (to the LEFT when viewed from above).',
    ),
    'joint_2': (
        'Shoulder Pitch (J2)',
        'With -25° ROS command, the upper arm should tilt FORWARD / DOWN (in the direction the gripper points).',
    ),
    'joint_3': (
        'Elbow Pitch (J3)',
        'With -25° ROS command, the forearm should bend DOWNWARD toward the table.',
    ),
    'joint_4': (
        'Wrist Pitch (J4)',
        'With +25° ROS command, the wrist/gripper should tilt UPWARD.',
    ),
    'joint_5': (
        'Wrist Roll (J5)',
        'With +25° ROS command, the gripper should roll around its axis.',
    ),
}


def send_cmd(ser, servo_id: str, deg: int):
    cmd = f'{servo_id} {deg}\n'
    ser.write(cmd.encode('utf-8'))
    time.sleep(0.05)


def clamp(val: int, lo: int, hi: int) -> int:
    return max(lo, min(hi, val))


def main():
    parser = argparse.ArgumentParser(description='Interactive ESP32 Servo Calibrator')
    parser.add_argument(
        '--port',
        type=str,
        default='socket://192.168.18.89:8888',
        help='Serial port or Wi-Fi URL (default: socket://192.168.18.37:8888)',
    )
    args = parser.parse_args()

    calib_path = SOURCE_CALIB_PATH if os.path.exists(SOURCE_CALIB_PATH) else os.path.join(
        get_package_share_directory('devotics_arm_moveit_config'),
        'config',
        'esp32_calibration.yaml',
    )

    with open(calib_path, 'r', encoding='utf-8') as fp:
        full_cfg = yaml.safe_load(fp)
    params = full_cfg['devotics_v1_esp32_bridge']['ros__parameters']

    print(f'Connecting to ESP32 at {args.port} ...')
    if args.port.startswith('socket://'):
        ser = serial.serial_for_url(args.port, timeout=2.0)
    else:
        ser = serial.Serial(args.port, int(params.get('baud_rate', 115200)), timeout=2.0)
    print('Connected!\n')

    # Move all joints to current HOME first
    print('Moving all joints to current HOME (0 rad)...')
    for i in range(1, 6):
        j = params[f'joint_{i}']
        home_deg = clamp(int(round(j['servo_home'] + j['offset_deg'])), j['servo_min'], j['servo_max'])
        send_cmd(ser, j['servo_id'], home_deg)
    send_cmd(ser, 'J6', int(params['gripper']['neutral_deg']))
    time.sleep(1.5)

    for i in range(1, 6):
        jname = f'joint_{i}'
        j = params[jname]
        title, expected_desc = JOINT_DESCRIPTIONS[jname]
        sid = j['servo_id']
        test_ros_deg = -25.0 if jname in ('joint_2', 'joint_3') else 25.0

        print('=' * 65)
        print(f'CALIBRATING {title} [{sid}]')
        print(f'  Current: direction={j["direction"]}, offset_deg={j["offset_deg"]}')
        print(f'  Expected: {expected_desc}')
        print('=' * 65)

        while True:
            home_deg = clamp(
                int(round(j['servo_home'] + j['offset_deg'])),
                j['servo_min'],
                j['servo_max'],
            )
            test_deg = clamp(
                int(round(j['servo_home'] + j['direction'] * test_ros_deg + j['offset_deg'])),
                j['servo_min'],
                j['servo_max'],
            )
            send_cmd(ser, sid, home_deg)
            time.sleep(0.8)
            print(f'  -> Sending {test_ros_deg:+.0f}° ROS command ({sid} {test_deg}°)...')
            send_cmd(ser, sid, test_deg)
            time.sleep(1.0)
            send_cmd(ser, sid, home_deg)

            choice = input(
                '  [Enter]=OK & Next | [f]=Flip direction | [+5/-5]=Adjust home offset | [r]=Replay: '
            ).strip().lower()

            if choice == '':
                break
            elif choice == 'f':
                j['direction'] = -int(j['direction'])
                print(f'  Flipped direction -> {j["direction"]}')
            elif choice == 'r':
                continue
            else:
                try:
                    delta = float(choice)
                    j['offset_deg'] = float(j['offset_deg']) + delta
                    print(f'  Updated offset_deg -> {j["offset_deg"]}')
                except ValueError:
                    print('  Invalid input. Use Enter, f, r, or a number like +5 / -10.')

    # Calibrate Gripper
    print('=' * 65)
    print('CALIBRATING Gripper (J6)')
    g = params['gripper']
    while True:
        print(f'  Current: open_deg={g["open_deg"]}, closed_deg={g["closed_deg"]}')
        send_cmd(ser, 'J6', int(g['open_deg']))
        time.sleep(1.0)
        send_cmd(ser, 'J6', int(g['closed_deg']))
        time.sleep(1.0)
        send_cmd(ser, 'J6', int(g['neutral_deg']))
        choice = input(
            '  [Enter]=OK & Save | [s]=Swap open/closed | [o <deg>]=Set open | [c <deg>]=Set closed: '
        ).strip().lower()
        if choice == '':
            break
        elif choice == 's':
            g['open_deg'], g['closed_deg'] = g['closed_deg'], g['open_deg']
            print(f'  Swapped -> open_deg={g["open_deg"]}, closed_deg={g["closed_deg"]}')
        elif choice.startswith('o '):
            g['open_deg'] = int(choice.split()[1])
        elif choice.startswith('c '):
            g['closed_deg'] = int(choice.split()[1])

    # Save to source YAML and installed share YAML
    with open(calib_path, 'w', encoding='utf-8') as fp:
        yaml.safe_dump(full_cfg, fp, sort_keys=False)
    print(f'\nSaved calibration to: {calib_path}')

    installed_calib = os.path.join(
        get_package_share_directory('devotics_arm_moveit_config'),
        'config',
        'esp32_calibration.yaml',
    )
    if os.path.exists(os.path.dirname(installed_calib)) and installed_calib != calib_path:
        with open(installed_calib, 'w', encoding='utf-8') as fp:
            yaml.safe_dump(full_cfg, fp, sort_keys=False)
        print(f'Updated installed calibration: {installed_calib}')

    ser.close()
    print('Calibration complete! Now run connectesp.sh and pick_and_place.py.')


if __name__ == '__main__':
    main()
