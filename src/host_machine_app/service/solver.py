
RELAY_SENSOR_DATA = True        # Whether to also relay the sensor data with the solution
DEFAULT_EYE_DISTANCE = 12       # Distance in mm between the sensor and the pupil | 12mm at the time of testing
SENSOR_X_DIS = 8.15             # Distance in mm between the two sensors on the x-axis
SENSOR_Y_DIS = 5.4              # Distance in mm between the two sensors on the y-axis

class Solver:
    def __init__(self, transmitter):
        self.transmitter = transmitter
        self.sensor_vectors = None
        self.eye_distance = DEFAULT_EYE_DISTANCE

        self.calc_sensor_vectors()

    def set_eye_distance(self, distance):
        self.eye_distance = distance
        self.calc_sensor_vectors()

    # This only needs to be calculated once, unless pupil distance changes
    def calc_sensor_vectors(self):
        # Calculate sensor grid 2D coordinates
        sensor_locations = []
        for i in range(4):
            for j in range(4):
                # Offset helps centre the sensor grid around location [0, 0, 0]
                # Calculated as (3 / 2) where 3 is (array length - 1) and 2 is to get the middle of the grid
                x = (j - 1.5) * SENSOR_X_DIS
                y = (i - 1.5) * SENSOR_Y_DIS
                sensor_locations.append((x, y))

        # Define pupil location in 3D space
        pupil_loc = [0, 0, self.eye_distance]

        # Calculate each sensor's vector
        sensor_vectors = []
        for (x, y) in sensor_locations:
            # Calculate this sensors vector from the pupil to the sensor
            sensor_vector = [x - pupil_loc[0], y - pupil_loc[1], -pupil_loc[2]]
            # Normalize the sensor vector
            length = (sensor_vector[0] ** 2 + sensor_vector[1] ** 2 + sensor_vector[2] ** 2) ** 0.5
            sensor_vector_n = [component / length for component in sensor_vector]
            sensor_vectors.append(sensor_vector_n)

        # Only change the list once the calculations are complete to avoid threading issues
        self.sensor_vectors = sensor_vectors

    def solve(self, data):
        # Scale each sensor vector by its corresponding value from the sensor data
        scaled_vectors = []
        for i in range(16):
            scaled_vector = [component * data[i] for component in self.sensor_vectors[i]]
            scaled_vectors.append(scaled_vector)

        # Sum the scaled vectors to get the overall eye direction vector
        eye_direction_vector = [0, 0, 0]
        for vec in scaled_vectors:
            eye_direction_vector[0] += vec[0]
            eye_direction_vector[1] += vec[1]
            eye_direction_vector[2] += vec[2]

        # Normalize the eye direction vector
        length = ((eye_direction_vector[0] ** 2
                  + eye_direction_vector[1] ** 2
                  + eye_direction_vector[2] ** 2)
                  ** 0.5)
        eye_direction_vector_n = [component / length for component in eye_direction_vector]

        if RELAY_SENSOR_DATA:
            self.transmitter.transmit(eye_direction_vector_n + data)
        else:
            self.transmitter.transmit(eye_direction_vector_n)
