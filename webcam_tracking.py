import cv2
import mediapipe as mp
import time

# Initialize MediaPipe Pose
mp_pose = mp.solutions.pose
pose = mp_pose.Pose(
    min_detection_confidence=0.5,
    min_tracking_confidence=0.5,
    model_complexity=1
)
mp_drawing = mp.solutions.drawing_utils

def list_cameras():
    """Test available camera indices."""
    available_ports = []
    for i in range(5):
        cap = cv2.VideoCapture(i, cv2.CAP_DSHOW)
        if cap.isOpened():
            print(f"Found camera at index {i}")
            available_ports.append(i)
            cap.release()
    return available_ports

def run_tracking():
    print("Searching for cameras...")
    cameras = list_cameras()
    
    if not cameras:
        print("No cameras found!")
        return

    # Try to pick the IR camera if possible, otherwise default to 0
    # Usually 0 is the main webcam, 1 or 2 might be the IR sensor
    camera_index = 0
    if len(cameras) > 1:
        print(f"Multiple cameras found: {cameras}. Defaulting to {camera_index}.")
        print("Edit the script to change 'camera_index' if this is not the IR camera.")
    
    cap = cv2.VideoCapture(camera_index, cv2.CAP_DSHOW)
    
    print(f"Starting tracking on Camera {camera_index}...")
    print("Press 'q' to quit.")

    while cap.isOpened():
        success, image = cap.read()
        if not success:
            print("Ignoring empty camera frame.")
            continue

        # Convert the BGR image to RGB
        image.flags.writeable = False
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # Process the image and detect the pose
        results = pose.process(image)

        # Draw the pose annotation on the image
        image.flags.writeable = True
        image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        
        if results.pose_landmarks:
            mp_drawing.draw_landmarks(
                image,
                results.pose_landmarks,
                mp_pose.POSE_CONNECTIONS,
                landmark_drawing_spec=mp_drawing.DrawingSpec(color=(0, 255, 0), thickness=2, circle_radius=2),
                connection_drawing_spec=mp_drawing.DrawingSpec(color=(0, 0, 255), thickness=2, circle_radius=2)
            )

        # Flip the image horizontally for a selfie-view display
        cv2.imshow('Laptop Camera Tracking', cv2.flip(image, 1))

        if cv2.waitKey(5) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    run_tracking()
