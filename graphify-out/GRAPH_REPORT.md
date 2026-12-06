# Graph Report - devotics_arm_v1  (2026-11-17)

## Corpus Check
- 44 files · ~23,338 words
- Verdict: corpus is large enough that graph structure adds value.
- Unclassified: 151 file(s) not represented in the graph (top: .stl 102, .ino 22, (none) 10)

## Summary
- 355 nodes · 562 edges · 25 communities (15 shown, 10 thin omitted)
- Extraction: 82% EXTRACTED · 18% INFERRED · 0% AMBIGUOUS · INFERRED: 103 edges (avg confidence: 0.88)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `e819c8f2`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- PCA9685 PWM Driver
- moveit_configs_utils
- esp32_bridge.py
- ESP32PWM
- Adafruit_BusIO_Register
- Devotics Arm V1 — Engineering Agent Directives
- install_setup
- rules/graphify.md
- workflows/graphify.md
- DevoticsV1ESP32Bridge
- Servo
- Adafruit_SPIDevice
- Adafruit_GenericDevice
- Adafruit_PWMServoDriver
- Adafruit_I2CDevice
- Devotics Arm V1 — Direct ESP32 Hardware Wiring & Bringup Guide (Without PCA9685)
- Enhanced Servo Library for ESP32
- ESP32PWM.h
- Adafruit BusIO/README.md
- Adafruit PWM Servo Driver Library/README.md
- AddDoxygenToGHPages.sh

## God Nodes (most connected - your core abstractions)
1. `ESP32PWM` - 48 edges
2. `Servo` - 26 edges
3. `Adafruit_BusIO_Register` - 25 edges
4. `Adafruit_SPIDevice` - 24 edges
5. `Adafruit_PWMServoDriver` - 23 edges
6. `Adafruit_GenericDevice` - 20 edges
7. `Adafruit_I2CDevice` - 19 edges
8. `DevoticsV1ESP32Bridge` - 11 edges
9. `Devotics Arm V1 — Direct ESP32 Hardware Wiring & Bringup Guide (Without PCA9685)` - 9 edges
10. `DevoticsV1PickAndPlace` - 8 edges

## Surprising Connections (you probably didn't know these)
- `Devotics Arm V1` --GOVERNED_BY--> `Engineering Roadmap`  [INFERRED]
  README.md → docs/engineering_roadmap.md
- `Devotics Arm V1` --CONTAINS_JOINT--> `J1 Base Yaw`  [INFERRED]
  README.md → docs/mechanical_dimensions.md
- `Forearm STLs` --PHYSICAL_STRUCTURE_FOR--> `J3 Elbow Pitch`  [INFERRED]
  hardware/stl/Ante_Brazo_01.stl → docs/mechanical_dimensions.md
- `Base Assembly STLs` --PHYSICAL_STRUCTURE_FOR--> `J1 Base Yaw`  [INFERRED]
  hardware/stl/Base_01.stl → docs/mechanical_dimensions.md
- `Upper Arm STLs` --PHYSICAL_STRUCTURE_FOR--> `J2 Shoulder Pitch`  [INFERRED]
  hardware/stl/Brazo_01.stl → docs/mechanical_dimensions.md

## Import Cycles
- None detected.

## Communities (25 total, 10 thin omitted)

### Community 0 - "PCA9685 PWM Driver"
Cohesion: 0.16
Nodes (17): Base Assembly STLs, Devotics Arm V1, ESP32 Controller, Forearm STLs, Gripper Actuator, Gripper STLs, J1 Base Yaw, J2 Shoulder Pitch (+9 more)

### Community 2 - "esp32_bridge.py"
Cohesion: 0.06
Nodes (33): ament_index_python_packages, argparse, builtin_interfaces_msg, control_msgs_action, clamp(), main(), Devotics Arm V1 — Interactive ESP32 Joint Direction & Home Offset Calibrator…, send_cmd() (+25 more)

### Community 3 - "ESP32PWM"
Cohesion: 0.09
Nodes (40): boolean, ESP32PWM, adjustFrequency, adjustFrequencyLocal, allocatenext, allocateTimer, attach, attachedState (+32 more)

### Community 4 - "Adafruit_BusIO_Register"
Cohesion: 0.09
Nodes (29): arduino, Adafruit_BusIO_Register, _address, _addrwidth, _buffer, _byteorder, _cached, _genericdevice (+21 more)

### Community 5 - "Devotics Arm V1 — Engineering Agent Directives"
Cohesion: 0.33
Nodes (5): 1. Project Identity & Purpose, 2. Core Operational Rules for AI Agents, 3. Kinematic Architecture, 4. Current Stage & Next Steps, Devotics Arm V1 — Engineering Agent Directives

### Community 6 - "install_setup"
Cohesion: 0.25
Nodes (5): connectesp.sh script, ext_setup_bash, install_setup, moveit_launch.sh script, view_robot_launch.sh script

### Community 9 - "DevoticsV1ESP32Bridge"
Cohesion: 0.26
Nodes (4): DevoticsV1ESP32Bridge, Node, Sweeps J1..J6 gently so the user can immediately verify physical movement., JointState

### Community 10 - "Servo"
Cohesion: 0.14
Nodes (25): esp32servo, Servo, attach, attached, detach, getPwm, max, min (+17 more)

### Community 11 - "Adafruit_SPIDevice"
Cohesion: 0.15
Nodes (25): Adafruit_SPIDevice, Adafruit_SPIDevice::Adafruit_SPIDevice(), begin, beginTransaction, beginTransactionWithAssertingCS, _begun, _cs, _dataMode (+17 more)

### Community 12 - "Adafruit_GenericDevice"
Cohesion: 0.12
Nodes (22): Adafruit_GenericDevice, Adafruit_GenericDevice::Adafruit_GenericDevice(), begin, _begun, end, _obj, read, _read_func (+14 more)

### Community 13 - "Adafruit_PWMServoDriver"
Cohesion: 0.18
Nodes (24): Adafruit_PWMServoDriver, Adafruit_PWMServoDriver::Adafruit_PWMServoDriver(), begin, getOscillatorFrequency, getPWM, _i2c, i2c_dev, _i2caddr (+16 more)

### Community 14 - "Adafruit_I2CDevice"
Cohesion: 0.15
Nodes (18): Adafruit_BusIO_Register::Adafruit_BusIO_Register(), Adafruit_BusIO_SPIRegType, Adafruit_I2CDevice, Adafruit_I2CDevice::Adafruit_I2CDevice(), _addr, address, begin, _begun (+10 more)

### Community 15 - "Devotics Arm V1 — Direct ESP32 Hardware Wiring & Bringup Guide (Without PCA9685)"
Cohesion: 0.14
Nodes (13): 1. Bill of Materials (Direct ESP32 Setup), 2. Step 1 — Set the Buck Converter Voltage FIRST (Critical Safety Step!), 3. Step 2 — Direct ESP32 + Buck Converter Wiring Diagram (No PCA9685), 4. ESP32 ↔ 6 Servos Direct Pin-by-Pin Table (Without PCA9685), 5. Step 3 — Flash the ESP32 Firmware (`USE_PCA9685 0`), 6. Step 4 — Test Single Joints in Serial Monitor (Optional Sanity Check), 7. Step 5 — Run MoveIt 2 + ESP32 Bridge + Pick-and-Place, 8. Fine-Tuning Joint Directions or Offsets (+5 more)

### Community 16 - "Enhanced Servo Library for ESP32"
Cohesion: 0.17
Nodes (11): Advanced PWM Control, Basic Servo Control, Documentation by Doxygen, Enhanced Servo Library for ESP32, Hardware Support, Key Features, Library Description:, License (+3 more)

### Community 17 - "ESP32PWM.h"
Cohesion: 0.20
Nodes (8): cstdint, esp32_hal_ledc, MCPWMTimerInfo, freq, initialized, operatorCount, operators, mcpwm

## Knowledge Gaps
- **92 isolated node(s):** `connectesp.sh script`, `_i2cdevice`, `_spidevice`, `_genericdevice`, `_spiregtype` (+87 more)
  These have ≤1 connection - possible missing edges or undocumented components. (Counts symbols only; 161 node(s) total have ≤1 connection when file, concept and rationale nodes are included.)
- **10 thin communities (<3 nodes) omitted from report** — run `graphify query` to explore isolated nodes.

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `ESP32PWM` connect `ESP32PWM` to `ESP32PWM.h`, `Servo`?**
  _High betweenness centrality (0.139) - this node is a cross-community bridge._
- **Why does `Adafruit_BusIO_Register` connect `Adafruit_BusIO_Register` to `Adafruit_SPIDevice`, `Adafruit_GenericDevice`, `Adafruit_I2CDevice`?**
  _High betweenness centrality (0.084) - this node is a cross-community bridge._
- **Why does `Adafruit_I2CDevice` connect `Adafruit_I2CDevice` to `Adafruit_BusIO_Register`, `Adafruit_PWMServoDriver`?**
  _High betweenness centrality (0.076) - this node is a cross-community bridge._
- **What connects `connectesp.sh script`, `_i2cdevice`, `_spidevice` to the rest of the system?**
  _92 weakly-connected nodes found - possible documentation gaps or missing edges._
- **Should `esp32_bridge.py` be split into smaller, more focused modules?**
  _Cohesion score 0.06201550387596899 - nodes in this community are weakly interconnected._
- **Should `ESP32PWM` be split into smaller, more focused modules?**
  _Cohesion score 0.09250693802035152 - nodes in this community are weakly interconnected._
- **Should `Adafruit_BusIO_Register` be split into smaller, more focused modules?**
  _Cohesion score 0.08870967741935484 - nodes in this community are weakly interconnected._