
import socket
import time
import struct

DATA_FILE = "../service/data_log_vertical1.csv"
REPLAY_SPEED = 5.0
UDP_PORT = 5000

PROTOCOL_VERSION = 2
PAYLOAD_FLAGS = 0b00000001

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sequence_number = 0
prev_timestamp = 40.0

with open(DATA_FILE, "r") as f:
    lines = f.readlines()
    for line in lines:
        data = line.strip().split(",")

        # Extract timestamp, sensor values and servo position from the data
        timestamp = float(data[0])
        values = list(map(int, data[1:17]))
        servo_pos = int(data[17]) if len(data) > 17 else 0

        # Construct payload
        data_to_send = []
        sequence_number = (sequence_number + 1) % 256
        payload_header = (PROTOCOL_VERSION << 16) | (sequence_number << 8) | PAYLOAD_FLAGS
        data_to_send += [payload_header]
        data_to_send += values
        data_to_send += [servo_pos]
        print(f"Replaying data with timestamp {timestamp:.3f}s, sequence number {sequence_number}, "
              f"sensor values {values} and servo position {servo_pos}")
        payload = struct.pack("<I17I", *data_to_send)

        # Wait for timing
        delay = timestamp - prev_timestamp
        prev_timestamp = timestamp
        time.sleep(delay / REPLAY_SPEED)
        # Send payload
        sock.sendto(payload, ("127.0.0.1", UDP_PORT))

    f.close()
    print("Finished replaying data.")
