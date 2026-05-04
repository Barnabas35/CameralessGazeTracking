
import receiver
import signal_processor
import solver
import transmitter
import command_handler

# Constants
LISTEN_PORT = 5000
TRANSMIT_PORT = 5001

class ServiceManager:
    def __init__(self):
        # Startup sequence
        self.my_transmitter = transmitter.Transmitter(TRANSMIT_PORT)
        self.my_solver = solver.Solver(self.my_transmitter)
        self.my_signal_processor = signal_processor.SignalProcessor(self.my_solver)
        self.my_receiver = receiver.Receiver(self.my_signal_processor, LISTEN_PORT)
        # Start handling commands
        self.my_command_handler = command_handler.CommandHandler(self)
        self.my_command_handler.start_thread()

    def start_services(self):
        self.my_receiver.start_thread()

    def stop_services(self):
        self.my_receiver.stop_thread()

    def calibrate(self):
        self.my_signal_processor.set_calibration()

    def update_eye_distance(self, distance):
        self.my_solver.set_eye_distance(distance)

    def quit_app(self):
        # Stopping services first
        self.stop_services()
        # Stopping command handler second
        self.my_command_handler.stop_thread()
        print("Application exited.")
        quit()

my_service_manager = ServiceManager()
