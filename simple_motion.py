import cv2
import numpy as np

def run_motion_detection():
    # Open the webcam (0 is usually the default laptop camera)
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
    
    if not cap.isOpened():
        print("Error: Could not open webcam.")
        return

    print("Starting Motion Detection...")
    print("Press 'q' to quit.")

    # Read two frames to establish a baseline
    ret, frame1 = cap.read()
    ret, frame2 = cap.read()

    while cap.isOpened():
        # Calculate the absolute difference between two frames
        diff = cv2.absdiff(frame1, frame2)
        
        # Convert to grayscale
        gray = cv2.cvtColor(diff, cv2.COLOR_BGR2GRAY)
        
        # Blur to remove noise
        blur = cv2.GaussianBlur(gray, (5, 5), 0)
        
        # Threshold to get binary image (white = motion, black = static)
        _, thresh = cv2.threshold(blur, 20, 255, cv2.THRESH_BINARY)
        
        # Dilate to fill in holes
        dilated = cv2.dilate(thresh, None, iterations=3)
        
        # Find contours of the moving objects
        contours, _ = cv2.findContours(dilated, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)

        # Draw rectangles around large movements
        for contour in contours:
            (x, y, w, h) = cv2.boundingRect(contour)
            
            # Ignore small movements
            if cv2.contourArea(contour) < 900:
                continue
                
            cv2.rectangle(frame1, (x, y), (x + w, y + h), (0, 255, 0), 2)
            cv2.putText(frame1, "Status: Movement", (10, 20), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3)

        # Display the frame
        cv2.imshow("Motion Detection", frame1)

        # Advance frames
        frame1 = frame2
        ret, frame2 = cap.read()

        if not ret:
            break

        if cv2.waitKey(1) & 0xFF == ord('q'):
            break

    cap.release()
    cv2.destroyAllWindows()

if __name__ == "__main__":
    run_motion_detection()
