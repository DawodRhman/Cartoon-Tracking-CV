import sys

try:
    from PyKinectV2 import *
    from PyKinectRuntime import PyKinectRuntime
except (OSError, ImportError, FileNotFoundError) as e:
    print(f"\nCRITICAL ERROR: Could not load Kinect drivers ({e}).")
    print("Please ensure you have installed the 'Kinect for Windows SDK v2.0'.")
    print("Download it from Microsoft: https://www.microsoft.com/en-us/download/details.aspx?id=44561")
    sys.exit(1)

import cv2
import numpy as np
import ctypes
import time

# Colors for drawing
SKELETON_COLORS = [
    (255, 0, 0), (0, 255, 0), (0, 0, 255), 
    (255, 255, 0), (255, 0, 255), (0, 255, 255)
]

class MotionTracker(object):
    def __init__(self):
        # Initialize Kinect with Color, Depth, and Body capabilities
        self.kinect = PyKinectRuntime(FrameSourceTypes_Color | FrameSourceTypes_Depth | FrameSourceTypes_Body)
        
        # Window setup
        self.window_name = "Kinect Motion Tracking"
        cv2.namedWindow(self.window_name, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(self.window_name, 960, 540)

    def draw_body_bone(self, joints, jointPoints, color, joint0, joint1):
        joint0State = joints[joint0].TrackingState
        joint1State = joints[joint1].TrackingState

        # Both joints must be tracked
        if (joint0State == TrackingState_NotTracked) or (joint1State == TrackingState_NotTracked): 
            return

        # If both are inferred, draw dashed/thinner (optional, here just draw)
        # If at least one is tracked, draw
        if (joint0State == TrackingState_Tracked) and (joint1State == TrackingState_Tracked):
            start = (int(jointPoints[joint0].x), int(jointPoints[joint0].y))
            end = (int(jointPoints[joint1].x), int(jointPoints[joint1].y))
            cv2.line(self.frame, start, end, color, 8)

    def draw_body(self, joints, jointPoints, color):
        # Torso
        self.draw_body_bone(joints, jointPoints, color, JointType_Head, JointType_Neck)
        self.draw_body_bone(joints, jointPoints, color, JointType_Neck, JointType_SpineShoulder)
        self.draw_body_bone(joints, jointPoints, color, JointType_SpineShoulder, JointType_SpineMid)
        self.draw_body_bone(joints, jointPoints, color, JointType_SpineMid, JointType_SpineBase)
        self.draw_body_bone(joints, jointPoints, color, JointType_SpineShoulder, JointType_ShoulderRight)
        self.draw_body_bone(joints, jointPoints, color, JointType_SpineShoulder, JointType_ShoulderLeft)
        self.draw_body_bone(joints, jointPoints, color, JointType_SpineBase, JointType_HipRight)
        self.draw_body_bone(joints, jointPoints, color, JointType_SpineBase, JointType_HipLeft)
    
        # Right Arm    
        self.draw_body_bone(joints, jointPoints, color, JointType_ShoulderRight, JointType_ElbowRight)
        self.draw_body_bone(joints, jointPoints, color, JointType_ElbowRight, JointType_WristRight)
        self.draw_body_bone(joints, jointPoints, color, JointType_WristRight, JointType_HandRight)
        self.draw_body_bone(joints, jointPoints, color, JointType_HandRight, JointType_HandTipRight)
        self.draw_body_bone(joints, jointPoints, color, JointType_WristRight, JointType_ThumbRight)

        # Left Arm
        self.draw_body_bone(joints, jointPoints, color, JointType_ShoulderLeft, JointType_ElbowLeft)
        self.draw_body_bone(joints, jointPoints, color, JointType_ElbowLeft, JointType_WristLeft)
        self.draw_body_bone(joints, jointPoints, color, JointType_WristLeft, JointType_HandLeft)
        self.draw_body_bone(joints, jointPoints, color, JointType_HandLeft, JointType_HandTipLeft)
        self.draw_body_bone(joints, jointPoints, color, JointType_WristLeft, JointType_ThumbLeft)

        # Right Leg
        self.draw_body_bone(joints, jointPoints, color, JointType_HipRight, JointType_KneeRight)
        self.draw_body_bone(joints, jointPoints, color, JointType_KneeRight, JointType_AnkleRight)
        self.draw_body_bone(joints, jointPoints, color, JointType_AnkleRight, JointType_FootRight)

        # Left Leg
        self.draw_body_bone(joints, jointPoints, color, JointType_HipLeft, JointType_KneeLeft)
        self.draw_body_bone(joints, jointPoints, color, JointType_KneeLeft, JointType_AnkleLeft)
        self.draw_body_bone(joints, jointPoints, color, JointType_AnkleLeft, JointType_FootLeft)


    def run(self):
        print("Starting Kinect Motion Tracking...")
        print("Press 'q' to quit.")
        print("Waiting for Kinect frames... (this may take a few seconds)")
        
        # Check if sensor is available
        try:
            if not self.kinect.is_sensor_available():
                print("\nWARNING: Kinect sensor reports it is NOT available.")
                print("Please check power and USB connection.")
        except Exception as e:
            print(f"Warning: Could not check sensor availability: {e}")
        
        frames_received = 0
        last_time = time.time()
        start_time = time.time()

        while True:
            # Check for new frames
            if self.kinect.has_new_color_frame():
                if frames_received == 0:
                    print("First color frame received!")
                frames_received += 1
                
                frame = self.kinect.get_last_color_frame()
                if frame is not None:
                    # Reshape to image format (1080, 1920, 4)
                    frame = frame.reshape((1080, 1920, 4)).astype(np.uint8)
                    # Resize for display if needed (optional, but good for performance)
                    # frame = cv2.resize(frame, (0,0), fx=0.5, fy=0.5) 
                    self.frame = frame

                    # Debug: Print frame info occasionally
                    if frames_received % 60 == 0:
                        print(f"Frame {frames_received}: Shape={frame.shape}, MaxVal={np.max(frame)}")

                    # Get bodies
                    if self.kinect.has_new_body_frame(): 
                        bodies = self.kinect.get_last_body_frame()
                        if bodies is not None: 
                            for i in range(0, self.kinect.max_body_count):
                                body = bodies.bodies[i]
                                if not body.is_tracked: 
                                    continue 
                                
                                joints = body.joints 
                                # Convert joint coordinates to color space 
                                try:
                                    joint_points = self.kinect.body_joints_to_color_space(joints)
                                    self.draw_body(joints, joint_points, SKELETON_COLORS[i])
                                except Exception as e:
                                    print(f"Error drawing body: {e}")

                    # Display
                    cv2.imshow(self.window_name, self.frame)
            
            # Print status if no frames for a while
            if frames_received == 0:
                if (time.time() - last_time > 5):
                    print("Still waiting for frames... Ensure Kinect is powered on and USB is connected.")
                    try:
                        if not self.kinect.is_sensor_available():
                            print("Sensor status: NOT AVAILABLE")
                        else:
                            print("Sensor status: Available (but no frames yet)")
                    except:
                        pass
                    last_time = time.time()
                
                if (time.time() - start_time > 15):
                    print("\n--- TROUBLESHOOTING GUIDE ---")
                    print("1. Ensure the Kinect light is ON (white Xbox logo).")
                    print("2. Check Windows Privacy Settings -> Camera -> Allow apps to access your camera -> ON.")
                    print("3. Ensure 'Kinect for Windows SDK v2.0' is installed.")
                    print("4. Try a different USB 3.0 port (Intel/Renesas controllers work best).")
                    print("5. Run 'Kinect Configuration Verifier' from the SDK to check for hardware issues.")
                    print("-------------------------------\n")
                    start_time = time.time() + 60 # Don't spam this message

            # Quit key
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break

        self.kinect.close()
        cv2.destroyAllWindows()

if __name__ == "__main__":
    try:
        game = MotionTracker()
        game.run()
    except Exception as e:
        print(f"Error: {e}")
        print("Ensure Kinect is connected and SDK v2.0 is installed.")
