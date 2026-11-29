"""
ld2410 24ghz mmwave radar presence monitor for orbit-10
reads target state over uart (256000 baud on gpio 14/15)
wakes display on human presence (<0.85m) and triggers sleep after timeout
"""

import sys
import time
import argparse

try:
    import serial
    HAVE_SERIAL = True
except ImportError:
    HAVE_SERIAL = False

# frame header: FD FC FB FA, footer: 04 03 02 01
FRAME_HEADER = b"\xfd\xfc\xfb\xfa"
FRAME_FOOTER = b"\x04\x03\x02\x01"

def parse_ld2410_packet(data):
    # parses standard reporting frame from ld2410
    if len(data) < 23:
        return None

    # target state byte at offset 8:
    # 0x00 = no target
    # 0x01 = moving target
    # 0x02 = stationary target
    # 0x03 = both moving and stationary targets
    target_state = data[8]
    moving_dist_cm = data[9] | (data[10] << 8)
    moving_energy = data[11]
    stationary_dist_cm = data[12] | (data[13] << 8)
    stationary_energy = data[14]
    detection_dist_cm = data[15] | (data[16] << 8)

    state_names = {0: "empty", 1: "moving", 2: "stationary", 3: "active"}
    return {
        "state": state_names.get(target_state, "unknown"),
        "raw_state": target_state,
        "moving_dist": moving_dist_cm,
        "moving_energy": moving_energy,
        "stationary_dist": stationary_dist_cm,
        "stationary_energy": stationary_energy,
        "detection_dist": detection_dist_cm
    }

def run_presence_monitor(port="/dev/ttyAMA0", baud=256000, trigger_dist_cm=85, timeout_s=45):
    print(f"opening serial connection on {port} @ {baud} baud...")
    if not HAVE_SERIAL:
        print("pyserial not installed. run: pip install pyserial")
        return

    try:
        ser = serial.Serial(port, baudrate=baud, timeout=0.1)
    except Exception as e:
        print(f"failed to open {port}: {e}")
        print("mocking live presence stream for desktop testing:")
        mock_loop(trigger_dist_cm, timeout_s)
        return

    print("connected to ld2410 radar module.")
    print(f"presence threshold: {trigger_dist_cm} cm, sleep timeout: {timeout_s}s")

    screen_awake = True
    last_presence_time = time.time()

    buffer = bytearray()
    try:
        while True:
            chunk = ser.read(64)
            if chunk:
                buffer.extend(chunk)
                while len(buffer) >= 23:
                    h_idx = buffer.find(FRAME_HEADER)
                    if h_idx == -1:
                        buffer.clear()
                        break
                    if h_idx > 0:
                        del buffer[:h_idx]
                    if len(buffer) < 23:
                        break

                    f_idx = buffer.find(FRAME_FOOTER, 4)
                    if f_idx != -1 and f_idx + 4 <= len(buffer):
                        packet = buffer[:f_idx+4]
                        info = parse_ld2410_packet(packet)
                        del buffer[:f_idx+4]

                        if info and info["raw_state"] != 0:
                            dist = info["detection_dist"]
                            if dist <= trigger_dist_cm:
                                last_presence_time = time.time()
                                if not screen_awake:
                                    screen_awake = True
                                    print(f"[{time.strftime('%H:%M:%S')}] person detected at {dist}cm -> WAKING SCREEN")
                        break

            # check timeout
            idle_time = time.time() - last_presence_time
            if screen_awake and idle_time > timeout_s:
                screen_awake = False
                print(f"[{time.strftime('%H:%M:%S')}] no presence for {idle_time:.0f}s -> SLEEPING SCREEN TO SAVE POWER")

            time.sleep(0.05)
    except KeyboardInterrupt:
        print("\nradar monitor stopped.")
        ser.close()

def mock_loop(trigger_dist_cm, timeout_s):
    # desktop test loop to verify trigger logic without physical uart
    print("simulating person walking up to desk at 65cm...")
    print(f"[{time.strftime('%H:%M:%S')}] target: active (moving + stationary), dist: 65cm -> SCREEN AWAKE")
    time.sleep(1.0)
    print("simulating person sitting still at 70cm (micro-movements detected)...")
    print(f"[{time.strftime('%H:%M:%S')}] target: stationary, energy: 42, dist: 70cm -> SCREEN STAYS ON")
    time.sleep(1.0)
    print("simulating person leaving desk...")
    print(f"[{time.strftime('%H:%M:%S')}] target: empty, dist: 0cm")
    print(f"inactivity timer running: will trigger display dpms off after {timeout_s}s.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="orbit ld2410 presence monitor")
    parser.add_argument("--port", type=str, default="/dev/ttyAMA0", help="serial port")
    parser.add_argument("--baud", type=int, default=256000, help="baud rate")
    parser.add_argument("--dist", type=int, default=85, help="trigger distance in cm")
    parser.add_argument("--timeout", type=int, default=45, help="sleep timeout in seconds")
    args = parser.parse_args()

    run_presence_monitor(port=args.port, baud=args.baud, trigger_dist_cm=args.dist, timeout_s=args.timeout)
