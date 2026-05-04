import threading
import socket
import struct
import time

# Constants
PROTOCOL_VERSIONS = [2]

class Receiver:

    def __init__(self, signal_processor, port):
        self.signal_processor = signal_processor
        self.port = port
        self.run = False
        self.thread = None
        self.last_sequence_number = -1
        self.values = None

        # Logging setup
        self.data_log = open("raw_data_log.csv", "w")
        self.first_timestamp = None

    def start_thread(self):
        self.run = True
        self.thread = threading.Thread(target=self.receive_loop)
        self.thread.start()

    def stop_thread(self):
        if self.thread is not None:
            self.run = False
            self.thread.join()
            self.last_sequence_number = -1
            self.data_log.close()

    def receive_loop(self):
        sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        sock.bind(("", self.port))

        while self.run:
            data, addr = sock.recvfrom(128)

            # Timestamp for logging
            if self.first_timestamp is None:
                self.first_timestamp = time.time()

            self.handle_data(data)

        sock.close()

    def handle_data(self, data):
        # Extract header information
        (header,) = struct.unpack("<I", data[:4])
        protocol_version = (header >> 16) & 0xFFFF
        sequence_number = (header >> 8) & 0xFF
        payload_flags = header & 0xFF

        # Check protocol version
        if protocol_version not in PROTOCOL_VERSIONS:
            print(f"This receiver does not support protocol v{protocol_version}")
            return

        # Check for sequence number continuity
        if self.last_sequence_number >= sequence_number:
            # Handle seq num overflow
            if not (self.last_sequence_number > 200 and sequence_number < 100):
                print(f"Out of order packet detected with sequence number {sequence_number} "
                      f"when the last sequence number was {self.last_sequence_number}")
                return

        # Update last sequence number
        self.last_sequence_number = sequence_number

        # Extract payload
        payload = struct.unpack(f"<{len(data) // 4}I", data)

        # Process payload flags
        if payload_flags & 1:
            # Sensor values plus servo positions
            values = payload[1:18]
        else:
            # Get only the values from the sensor payload
            values = payload[1:17]

        # Log raw data
        self.data_log.write(f"{time.time() - self.first_timestamp:.3f}," + ",".join(map(str, values)) + "\n")

        # Hand values to the signal processor
        self.signal_processor.process_data(values, payload_flags)
