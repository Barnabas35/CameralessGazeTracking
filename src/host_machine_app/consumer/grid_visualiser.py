
import pygame
import socket
import threading
import math

from numpy.ma.extras import average

# Constants
LISTEN_PORT = 5001
SENSOR_X_DIS = 8.15             # Distance in mm between the two sensors on the x-axis
SENSOR_Y_DIS = 5.4              # Distance in mm between the two sensors on the y-axis
CORRECTION_FACTOR = 2.0         # Correction factor to scale results to real world
LOG_ACCURACY = True

sensor_grid_ratio = SENSOR_X_DIS / SENSOR_Y_DIS

# Setup pygame
pygame.init()
screen = pygame.display.set_mode((700, 700))
pygame.display.set_caption("Grid Visualiser")

# Setup socket
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(("", LISTEN_PORT))

# Logger setup
if LOG_ACCURACY:
    accuracy_log = open("accuracy_log.csv", "w")
    accuracy_log.write("Calculated Angle,Servo Angle,Absolute Error\n")

# Global variables
new_values = False
values = []
accuracy_tracker = []

def receive_loop():
    global new_values, values
    while True:
        data, addr = sock.recvfrom(1024)
        message = data.decode()
        values = list(map(float, message.split(",")))
        new_values = True

# Start receiving thread
recv_thread = threading.Thread(target=receive_loop, daemon=True)
recv_thread.start()

while True:
    # Handle pygame events
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            if LOG_ACCURACY:
                accuracy_log.close()
            quit()

    if new_values:
        new_values = False

        # Clear screen
        screen.fill((50, 50, 100))

        # Try to get sensor values
        sensor_values = []
        try:
            sensor_values = values[3:19]
        except IndexError:
            pass

        # Draw grid
        for i in range(16):
            # Default circle color
            color = (0, 0, 0)
            # Calculate circle color based on sensor value if available
            if sensor_values:
                intensity = max(1, int(sensor_values[i])) / 425000
                intensity = max(0, min(255, round(intensity * 255)))
                color = (intensity, intensity, intensity)

            pygame.draw.circle(screen, color, (int(i / 4) * 100 * sensor_grid_ratio + 103, (i % 4) * 100 + 200), 40)

            if sensor_values:
                font = pygame.font.SysFont(None, 24)
                text = font.render(str(int(sensor_values[i])), True, (0, 100, 0))
                text_rect = text.get_rect(center=(int(i / 4) * 100 * sensor_grid_ratio + 103, (i % 4) * 100 + 200))
                screen.blit(text, text_rect)

        # Get vector from first 3 values
        vector = values[:3]

        # Draw vector
        color = (255, 0, 0)
        center_x, center_y = 350, 350
        end_x = center_x + int(vector[0] * 750)
        end_y = center_y + int(vector[1] * 750)
        pygame.draw.circle(screen, color, (end_y, end_x), 10)

        # Try to get and draw servo angle
        servo_angle = 0
        try:
            servo_angle = (((values[19] - 500) / 1750) * 180) - 90
            font = pygame.font.SysFont(None, 36)
            text = font.render(f"Servo Angle: {servo_angle:.2f}°", True, (255, 255, 255))
            screen.blit(text, (10, 10))
        except IndexError:
            pass

        # Accuracy testing -----------------------
        # Convert vector to radians
        angle = math.atan2(vector[2], vector[0])
        # Convert radians to degrees and adjust so 0 is looking straight ahead
        angle_degrees = math.degrees(angle) + 90
        # Apply correction factor
        angle_degrees *= CORRECTION_FACTOR
        # Display angle on screen
        font = pygame.font.SysFont(None, 36)
        text = font.render(f"Angle: {angle_degrees:.2f}°", True, (255, 255, 255))
        screen.blit(text, (10, 50))

        # Display error over time
        accuracy_tracker.append(abs(angle_degrees - servo_angle))
        average_error = average(accuracy_tracker)
        text = font.render(f"Average Error: {average_error:.2f}°", True, (255, 255, 255))
        screen.blit(text, (10, 90))

        # Log accuracy if enabled
        if LOG_ACCURACY:
            accuracy_log.write(f"{angle_degrees:.2f},{servo_angle:.2f},{abs(angle_degrees - servo_angle)}\n")

        pygame.display.flip()