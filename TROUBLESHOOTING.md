# Kinect v2 Troubleshooting Guide

Your Kinect is detected by Windows, but the software cannot access it. This is a common hardware/power issue.

## 1. The "White Light" Test
Look at the Xbox logo on the right side of the Kinect bar.
*   **Is it glowing white?**
    *   **YES**: The Kinect has power. The issue is likely the USB connection or Drivers.
    *   **NO (Off or Blinking)**: The Kinect is **not getting enough power**.

## 2. The Adapter
You **cannot** plug an Xbox One Kinect directly into a PC USB port. You must use a **Kinect Adapter for Windows**.
*   This adapter has two parts:
    1.  A power brick that plugs into the wall.
    2.  A USB hub that connects to the PC and the Kinect.
*   **Check connections**: Ensure the power cable is firmly plugged into the adapter and the wall.

## 3. USB 3.0 Issues
The Kinect v2 requires a **perfect** USB 3.0 connection.
*   **Blue Ports Only**: Ensure you are using a blue (or red) USB 3.0 port. Black ports (USB 2.0) will **not** work.
*   **Try Back Ports**: If using a desktop, use the USB ports on the back of the case (directly on the motherboard), not the front panel.
*   **Controller Incompatibility**: Some USB 3.0 chips (ASMedia, VIA) have issues with Kinect. Intel and Renesas controllers work best.

## 4. Privacy Settings (Windows 10/11)
Even if you allowed it, double check:
1.  Press `Start` and type "Camera Privacy Settings".
2.  Ensure **"Camera access"** is **ON**.
3.  Ensure **"Let desktop apps access your camera"** is **ON**.

## 5. Driver Re-installation
1.  Open **Device Manager**.
2.  Look for **"Kinect Sensor Devices"**.
3.  Right-click "WDF KinectSensor Interface 0" -> **Uninstall device**.
4.  Unplug the Kinect USB.
5.  Restart your computer.
6.  Plug the Kinect USB back in.
