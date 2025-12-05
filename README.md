# Python Motion Tracking with Xbox One Kinect (Kinect v2)

This project sets up a motion tracking environment using Python and the Kinect for Xbox One (v2) sensor.

## Prerequisites

1.  **Hardware**:
    *   Xbox One Kinect Sensor (Kinect v2).
    *   Kinect Adapter for Windows (USB 3.0).
    *   Windows 8, 10, or 11 (64-bit).
    *   USB 3.0 port (Intel or Renesas controller preferred).

2.  **Drivers**:
    *   Install the **Kinect for Windows SDK 2.0**. You can download it from Microsoft's website.
    *   Ensure your Kinect is recognized in Device Manager under "Kinect Sensor Devices".

## Environment Setup

The Python environment has been set up with the following dependencies:
*   `numpy`
*   `opencv-python`
*   `comtypes`
*   `pykinect2` (Patched version included in this folder)

To activate the environment:
```powershell
.\venv\Scripts\Activate.ps1
```

## Running the Tracker

Run the main script:
```powershell
python motion_tracking.py
```
This will open a window showing the Kinect color stream with skeletal tracking overlaid.

## Using Two Kinects

**Important Limitation**: The official Kinect for Windows SDK v2.0 and drivers **do not support connecting two Kinect v2 sensors to the same computer**. This is due to the high USB 3.0 bandwidth requirements and driver limitations.

To use two Kinects, you have two main options:

1.  **Two Computers (Recommended)**:
    *   Connect each Kinect to a separate computer.
    *   Run a script on each computer to process data.
    *   Send the tracking data (e.g., joint coordinates) from one computer to the other over the network (using Sockets, MQTT, etc.).

2.  **Libfreenect2 (Advanced)**:
    *   Use the open-source `libfreenect2` driver instead of the official SDK.
    *   This *might* allow multiple Kinects if you have multiple independent USB 3.0 controllers on your motherboard (or add-on cards).
    *   Note: `pykinect2` relies on the official SDK, so you would need to use a different Python wrapper for `libfreenect2` (like `pylibfreenect2`).

### Example: Networking Approach
If you choose option 1, you can modify `motion_tracking.py` to send data:
```python
import socket
import json

# On Client PC (Kinect 2)
sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
# ... inside loop ...
    # Send joint data
    data = {'joint_x': x, 'joint_y': y}
    sock.sendto(json.dumps(data).encode(), ("MAIN_PC_IP", 5005))
```
