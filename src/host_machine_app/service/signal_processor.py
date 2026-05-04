
# Constants
DATA_REORDER = [4, 5, 6, 7, 0, 1, 2, 3, 11, 10, 9, 8, 15, 14, 13, 12]

class SignalProcessor:
    def __init__(self, solver):
        self.solver = solver
        self.data = [0] * 16
        self.calibration_data = [0] * 16
        self.sample_division = 1
        self.data_sum = [0] * 16
        self.packet_count = 1

    def set_calibration(self):
        self.calibration_data = list(self.data).copy()
        print(f"Calibration data set.")

    def process_data(self, data, flags):
        self.data = data

        # Remove calibration values from the current values
        # THIS MUST HAPPEN BEFORE REORDERING THE VALUES
        calibrated_data = [max(1, self.data[i] - self.calibration_data[i]) for i in range(16)]

        # Reorder values
        ordered_data = [0] * 16
        for i in range(16):
            ordered_data[i] = calibrated_data[DATA_REORDER[i]]

        # Average values over a number of packets to reduce noise
        if self.sample_division > 1:
            if self.packet_count != self.sample_division:
                for i in range(16):
                    self.data_sum[i] += ordered_data[i]
                self.packet_count += 1
                return
            averaged_data = [self.data_sum[i] / self.sample_division for i in range(16)]
            self.data_sum = [0] * 16
            self.packet_count = 1
        else:
            averaged_data = ordered_data

        # Check if servo flag is set
        if flags & 1:
            servo_pos = data[16]
            # Hand values to the solver
            self.solver.solve(averaged_data + [servo_pos])
        else:
            # Hand values to the solver
            self.solver.solve(averaged_data)
