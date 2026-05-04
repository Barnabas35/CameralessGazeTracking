
import socket

class Transmitter:
    def __init__(self, port):
        self.port = port
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

    def transmit(self, data):
        # Compile message
        message = ""
        for value in data:
            message += f"{value},"

        message = message.strip(",")

        # Transmit message
        self.sock.sendto(message.encode(), ("127.0.0.1", self.port))
