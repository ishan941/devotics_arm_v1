cd ~/devotics_arm_v1_ws/src/devotics_arm_v1
source install/setup.bash
ros2 run devotics_arm_moveit_config esp32_bridge.py --port socket://192.168.18.89:8888
