# Camera-less Gaze Tracking

Camera-less gaze tracking Python software application and firmware.

This repository contains multiple software applications required to for the full operation of the project.


![Logo](https://github.com/Barnabas35/CameralessGazeTracking/blob/main/resources/hardware.png)


## Overview
The following are the individual applications and their purpose.

- **Firmware** – Embedded software for the hardware.
- **Gaze Tracking Service** – Main software processing sensor data.
- **Virtual Sensor Module** – Software emulator of the hardware.
- **Data Replayer** – Replays previously logged data in the same format and with the same timing.
- **Graph Visualiser** – Displays both the raw and processed data in the same graphical window.
- **Accuracy Graph Script** – Generates a graph to visualise the accuracy of the system using logged data.
## Configuration Variables

To run this project, you will need to change the following configuration variables in the firmware.

`SSID` Set this to your Wi-Fi routers SSID.

`PASSWORD` Set this to your Wi-Fi routers password.

`DEST_IP` Set this to the local IP address of your host machine.


## Deployment

The firmware must be uploaded to an ESP32-S3 on the development board Waveshare ESP32 S3 Zero.

This microcontroller must be used with compatible hardware and be connected to the same LAN as the host machine.


## FAQ

#### Is the custom hardware required to run this project?

No. There is a hardware emulator in the software package.

#### What operating systems are supported?

The software runs using the Python interpreter and has been tested on Windows and Linux.
