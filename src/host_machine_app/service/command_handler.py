
import threading

class CommandHandler:
    def __init__(self, service_manager):
        self.service_manager = service_manager
        self.thread = None
        self.run = False

    def start_thread(self):
        self.run = True
        self.thread = threading.Thread(target=self.input_loop)
        self.thread.start()

    def stop_thread(self):
        if self.thread is not None:
            self.run = False
            self.thread.join()

    def input_loop(self):
        print("Enter 'start' to run services.")
        while self.run:
            command = input("GazeTracker> ").strip().lower()
            self.handle_command(command)

    def handle_command(self, command):
        if command == "start":
            self.service_manager.start_services()

        elif command == "stop":
            self.service_manager.stop_services()

        elif command == "calibrate" or command == "c":
            self.service_manager.calibrate()

        elif command.startswith("distance"):
            try:
                distance = float(command.split()[1])
                self.service_manager.update_eye_distance(distance)
            except (IndexError, ValueError):
                print("Invalid distance command.")

        elif command == "quit" or command == "q":
            self.service_manager.quit_app()

        else:
            print(f"Unknown command.")