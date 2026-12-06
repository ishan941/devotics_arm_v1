# Devotics Arm V1 — Direct ESP32 Hardware Wiring & Bringup Guide (Without PCA9685)

This guide walks you step-by-step through wiring your **6 Servos (3× MG996R + 3× MG90S)** **directly to the ESP32** (without a PCA9685), powered safely by your **12V 20A SMPS** and **10A/100W Buck Converter**, and running **MoveIt 2 + Autonomous Pick-and-Place** over Wi-Fi or USB.

---

## 1. Bill of Materials (Direct ESP32 Setup)

| Component | Quantity | Specification / Role |
| :--- | :---: | :--- |
| **Main Power Supply (SMPS)** | 1 | `12V DC, 20A` Switching Power Supply |
| **DC-DC Step-Down Buck Converter** | 1 | `10A / 100W (12A Max)` (`5–40V IN` → `1.2–36V OUT`) |
| **Microcontroller** | 1 | **ESP32 DevKit V1** (Powered via USB cable during testing) |
| **Heavy Load Joints (`J1, J2, J3`)** | 3 | **MG996R** Metal-Gear Servos (Base Yaw, Shoulder Pitch, Elbow Pitch) |
| **Wrist & Gripper Joints (`J4, J5, J6`)** | 3 | **MG90S** Micro Metal-Gear Servos (Wrist Pitch, Wrist Roll, Gripper) |

---

## 2. Step 1 — Set the Buck Converter Voltage FIRST (Critical Safety Step!)

> [!CAUTION]
> **DO NOT connect any servos to the Buck Converter until you have tuned the output voltage with a multimeter!**
> - **MG996R** operating range: `4.8V – 6.6V`
> - **MG90S** operating range: `4.8V – 6.0V MAX` (Voltages above `6.0V` will permanently burn out the small MG90S control boards under load).

### Voltage Tuning Procedure:
1. Leave the **OUT+** and **OUT-** terminals of the Buck Converter **disconnected**.
2. Connect the **12V 20A SMPS** to the Buck Converter input:
   - SMPS **`+V (+12V)`** $\longrightarrow$ Buck Converter **`IN+`**
   - SMPS **`-V (GND)`** $\longrightarrow$ Buck Converter **`IN-`**
3. Turn on the SMPS and place your **Multimeter** probes (set to DC Volts) across Buck Converter **`OUT+`** and **`OUT-`**.
4. Turn the small brass screw on the Buck Converter's blue potentiometer until your multimeter reads:
   $$\mathbf{5.6\text{ V} \text{ to } 5.8\text{ V}} \quad (\text{Ideal target: } \mathbf{5.7\text{ V}})$$
5. Turn **OFF** the SMPS before wiring the servos.

---

## 3. Step 2 — Direct ESP32 + Buck Converter Wiring Diagram (No PCA9685)

> [!IMPORTANT]
> **Two Golden Rules of Direct ESP32 Servo Wiring:**
> 1. **NEVER connect Servo Red (`+V`) wires to the ESP32 `5V/VIN` or `3V3` pin!** All 6 Servo Red wires connect **ONLY** to the Buck Converter **`OUT+ (+5.7V)`** rail.
> 2. **ALWAYS connect ESP32 `GND` to Buck Converter `OUT- (GND)`!** Without this **Common Ground** wire, the PWM signals have no reference and the servos will jitter wildly or not move at all.

```text
================================================================================
              POWER & COMMON GROUND WIRING (WITHOUT PCA9685)
================================================================================

 [ 220V AC Mains ]
        │
        ▼
 [ 12V 20A SMPS ]
   ├── (+V) +12V ──────► [ IN+ ]  10A/100W Buck Converter  [ OUT+ (+5.7V) ] ───► RED (+V) Rail for ALL 6 Servos (J1..J6)
   └── (-V)  GND ──────► [ IN- ]  (Adjusted to 5.7V DC!)   [ OUT- (GND)   ] ───► BROWN/BLACK (GND) Rail for ALL 6 Servos
                                                                    │
                                                                    └──────────► ESP32 [ GND ] Pin (COMMON GROUND!)


================================================================================
              PWM SIGNAL WIRING (ESP32 GPIO ↔ 6 SERVOS DIRECTLY)
================================================================================

   ┌─────────────────────────┐
   │      ESP32 DevKit       │
   │                         │
   │   GPIO 25 ──────────────┼────► J1 (Base Yaw)       - MG996R #1 [Yellow/Orange Signal]
   │   GPIO 26 ──────────────┼────► J2 (Shoulder Pitch) - MG996R #2 [Yellow/Orange Signal]
   │   GPIO 27 ──────────────┼────► J3 (Elbow Pitch)    - MG996R #3 [Yellow/Orange Signal]
   │   GPIO 14 ──────────────┼────► J4 (Wrist Pitch)    - MG90S  #1 [Yellow/Orange Signal]
   │   GPIO 12 ──────────────┼────► J5 (Wrist Roll)     - MG90S  #2 [Yellow/Orange Signal]
   │   GPIO 13 ──────────────┼────► J6 (Gripper Jaws)   - MG90S  #3 [Yellow/Orange Signal]
   │                         │
   │   GND     ──────────────┼────► Buck Converter [ OUT- (GND) ]   [Common Ground]
   │   [USB Port]            │
   └───────────┬─────────────┘
               │
               ▼
     [ 5V USB Cable / PC ]
   (Powers the ESP32 board)
```

---

## 4. ESP32 ↔ 6 Servos Direct Pin-by-Pin Table (Without PCA9685)

Each servo has **3 wires**:
- **Yellow / Orange** = **PWM Signal** $\longrightarrow$ Connect to **ESP32 GPIO Pin** in the table below
- **Red** = **+5.7V Power** $\longrightarrow$ Connect to **Buck Converter `OUT+`**
- **Brown / Black** = **Ground** $\longrightarrow$ Connect to **Buck Converter `OUT-` (shared with ESP32 `GND`)**

| Servo ID | Robot Joint in ROS | Physical Joint Role | Servo Type | Servo Signal Wire → **ESP32 Pin** | Servo Red Wire (`+V`) | Servo Brown Wire (`GND`) |
| :---: | :--- | :--- | :---: | :---: | :--- | :--- |
| **`J1`** | `joint_1` | **Base Yaw** (`Eje Central`) | **MG996R #1** | **`GPIO 25`** (`D25`) | Buck `OUT+ (+5.7V)` | Buck `OUT- (GND)` |
| **`J2`** | `joint_2` | **Shoulder Pitch** (`Antebrazo`) | **MG996R #2** | **`GPIO 26`** (`D26`) | Buck `OUT+ (+5.7V)` | Buck `OUT- (GND)` |
| **`J3`** | `joint_3` | **Elbow Pitch** (`Brazo`) | **MG996R #3** | **`GPIO 27`** (`D27`) | Buck `OUT+ (+5.7V)` | Buck `OUT- (GND)` |
| **`J4`** | `joint_4` | **Wrist Pitch** (`Muñeca`) | **MG90S #1** | **`GPIO 14`** (`D14`) | Buck `OUT+ (+5.7V)` | Buck `OUT- (GND)` |
| **`J5`** | `joint_5` | **Wrist Roll** (`Base de la garra`) | **MG90S #2** | **`GPIO 12`** (`D12`) | Buck `OUT+ (+5.7V)` | Buck `OUT- (GND)` |
| **`J6`** | `gripper` | **Gripper Jaws** (`Pinza1 / Pinza2`) | **MG90S #3** | **`GPIO 13`** (`D13`) | Buck `OUT+ (+5.7V)` | Buck `OUT- (GND)` |
| **GND** | — | **ESP32 Logic Ground Reference** | — | **ESP32 `GND`** | — | **Buck `OUT- (GND)`** |

---

## 5. Step 3 — Flash the ESP32 Firmware (`USE_PCA9685 0`)

1. Open [esp32_arm_v1_firmware.ino](file:///home/ishan/devotics_arm_v1_ws/src/devotics_arm_v1/firmware/ros_bridge/esp32_arm_v1_firmware/esp32_arm_v1_firmware.ino) in **Arduino IDE**.
2. Install the library **`ESP32Servo`** (by Kevin Harrington / John K. Bennett) via *Sketch → Include Library → Manage Libraries*.
3. Verify line 27 is set to Direct GPIO mode (`0`):
   ```cpp
   #define USE_PCA9685 0
   ```
   *(Your GPIO pins are defined on line 48: `const uint8_t SERVO_PINS[6] = {25, 26, 27, 14, 12, 13};`)*
4. Upload the sketch to your ESP32 and open the **Arduino Serial Monitor (`115200` baud)**:
   - If `USE_WIFI` is `1`, it will print:
     ```text
     WiFi Ready IP: 192.168.x.x
     READY Devotics Arm V1 ESP32 Firmware
     ```
   - All 6 servos will automatically move to **`90°` (`HOME`)**. Attach your servo horns in this pose so the physical arm matches the **RViz Home Pose**!

---

## 6. Step 4 — Test Single Joints in Serial Monitor (Optional Sanity Check)

In Arduino Serial Monitor (`115200` baud, line ending = **Newline**):
- `PING` $\longrightarrow$ Replies `PONG`
- `J1 110` $\longrightarrow$ Moves Base (`GPIO 25`) smoothly to `110°`
- `J1 90` $\longrightarrow$ Moves Base back to `90°`
- `J6 115` $\longrightarrow$ Opens Gripper (`GPIO 13`)
- `J6 65` $\longrightarrow$ Closes Gripper (`GPIO 13`)
- `HOME` $\longrightarrow$ Returns all 6 servos (`J1..J6`) smoothly to `90°`

---

## 7. Step 5 — Run MoveIt 2 + ESP32 Bridge + Pick-and-Place

Open **3 terminals** on your Ubuntu machine:

### Terminal 1: Launch MoveIt 2 & RViz
```bash
cd ~/devotics_arm_v1_ws/src/devotics_arm_v1
./moveit_launch.sh
```

### Terminal 2: Connect the ROS 2 → ESP32 Bridge
**Option A — Over Wi-Fi (using the IP printed in Serial Monitor, port `8888`):**
```bash
cd ~/devotics_arm_v1_ws/src/devotics_arm_v1
source install/setup.bash
ros2 run devotics_arm_moveit_config esp32_bridge.py --port socket://192.168.18.37:8888
```
*(Replace `192.168.18.37` with the IP address printed by your ESP32 in Serial Monitor!)*

**Option B — Over USB Cable (`/dev/ttyUSB0`):**
```bash
cd ~/devotics_arm_v1_ws/src/devotics_arm_v1
source install/setup.bash
ros2 run devotics_arm_moveit_config esp32_bridge.py --port /dev/ttyUSB0
```

### Terminal 3: Run Autonomous Pick-and-Place
```bash
cd ~/devotics_arm_v1_ws/src/devotics_arm_v1
source install/setup.bash
ros2 run devotics_arm_moveit_config pick_and_place.py
```
*(Or add `--loop` for continuous pick-and-place cycles!)*

---

## 8. Fine-Tuning Joint Directions or Offsets
If any physical joint moves in the **opposite direction** of RViz:
1. Open [esp32_calibration.yaml](file:///home/ishan/devotics_arm_v1_ws/src/devotics_arm_v1/devotics_arm_moveit_config/config/esp32_calibration.yaml).
2. Flip `direction: 1` $\longleftrightarrow$ `direction: -1` (or adjust `offset_deg: 0.0`).
3. Rebuild:
   ```bash
   cd ~/devotics_arm_v1_ws/src/devotics_arm_v1
   colcon build --packages-select devotics_arm_moveit_config --allow-overriding devotics_arm_moveit_config
   ```
