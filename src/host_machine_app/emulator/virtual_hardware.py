import socket
import struct
import pygame
import time
import math

UDP_PORT = 5000
DATA_REORDER = [1, 5, 9, 13, 0, 4, 8, 12, 14, 10, 6, 2, 15, 11, 7, 3]
sensor_x_dis = 8.15     # Distance in mm between the two sensors on the x-axis
sensor_y_dis = 5.4      # Distance in mm between the two sensors on the y-axis
sensor_grid_ratio = sensor_x_dis / sensor_y_dis

# Pygame window setup
pygame.init()
screen = pygame.display.set_mode((700, 700))
pygame.display.set_caption("Sensor Emulator")
screen.fill((50, 50, 100))
pygame.display.flip()

# Socket setup
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)

# Payload
PROTOCOL_VERSION = 2
PAYLOAD_FLAGS = 0b00000000
sequence_number = 0

# Calc sensor locations
sensor_locs = []
for i in range (16):
    sensor_locs.append((int(i / 4) * 100 + 200, (i % 4) * 100 + 200))

while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()

    # Getting mouse position
    mouse_x, mouse_y = pygame.mouse.get_pos()

    values = [0] * 16
    # Simulate sensor values based on distance from mouse position to sensor locations
    for i in range(16):
        dis_x = mouse_x - sensor_locs[i][0]
        dis_y = mouse_y - sensor_locs[i][1]
        distance = math.sqrt(dis_x**2 + dis_y**2)
        values[i] = max(0, int((500 - distance) * 5000))

    for i in range(16):
        # 24bit sample resolution
        intensity = int(values[i]) / 3500000

        # 8bit grayscale color
        intensity = max(0, min(255, round(intensity * 255)))
        color = (intensity, intensity, intensity)

        pygame.draw.circle(screen, color, (sensor_locs[i][0], sensor_locs[i][1]), 40)

    pygame.display.flip()

    # Reorder values according to DATA_REORDER
    values = [values[DATA_REORDER[i]] for i in range(16)]

    # Add header
    sequence_number = (sequence_number + 1) % 256
    payload_header = (PROTOCOL_VERSION << 16) | (sequence_number << 8) | PAYLOAD_FLAGS
    payload = [payload_header] + values

    data = struct.pack("<17I", *payload)

    # Send data
    sock.sendto(data, ("127.0.0.1", UDP_PORT))

    time.sleep(0.05)

