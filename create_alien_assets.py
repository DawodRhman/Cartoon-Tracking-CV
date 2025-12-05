import cv2
import numpy as np
import os

BASE_DIR = r"C:\users\user\Desktop\motion tracking\assets\aliens"

def ensure_dir(path):
    if not os.path.exists(path):
        os.makedirs(path)

def create_blank_png(width, height):
    return np.zeros((height, width, 4), dtype=np.uint8)

def save_img(folder, name, img):
    ensure_dir(folder)
    cv2.imwrite(os.path.join(folder, name), img)
    print(f"Saved {os.path.join(folder, name)}")

# --- Type 1: Forest Spirit (White, Glowy, Kodama-ish) ---
def create_forest_spirit():
    folder = os.path.join(BASE_DIR, "type1")
    
    # Head: White, slightly irregular circle, black eyes
    img = create_blank_png(200, 200)
    # Glow/Blurry edge
    cv2.circle(img, (100, 100), 80, (255, 255, 255, 200), -1)
    cv2.circle(img, (100, 100), 75, (240, 255, 240, 255), -1)
    # Eyes
    cv2.circle(img, (70, 90), 10, (0, 0, 0, 255), -1)
    cv2.circle(img, (130, 90), 10, (0, 0, 0, 255), -1)
    # Mouth
    cv2.circle(img, (100, 130), 5, (0, 0, 0, 255), -1)
    save_img(folder, "head.png", img)

    # Torso: White blob
    img = create_blank_png(200, 300)
    cv2.ellipse(img, (100, 150), (80, 120), 0, 0, 360, (240, 255, 240, 255), -1)
    save_img(folder, "torso.png", img)

    # Limbs: Simple white sticks
    img = create_blank_png(100, 300)
    cv2.line(img, (50, 20), (50, 280), (240, 255, 240, 255), 40)
    save_img(folder, "arm_upper.png", img)
    save_img(folder, "arm_lower.png", img)
    save_img(folder, "leg_upper.png", img)
    save_img(folder, "leg_lower.png", img)

# --- Type 2: Shadow Spirit (Black, Mask, No-Face-ish) ---
def create_shadow_spirit():
    folder = os.path.join(BASE_DIR, "type2")
    
    # Head: Black with White Mask
    img = create_blank_png(200, 250)
    # Black hood
    cv2.ellipse(img, (100, 125), (90, 120), 0, 0, 360, (20, 20, 20, 240), -1)
    # White Mask
    cv2.ellipse(img, (100, 100), (50, 70), 0, 0, 360, (255, 255, 255, 255), -1)
    # Mask markings
    cv2.ellipse(img, (80, 90), (5, 2), 0, 0, 360, (100, 0, 100, 255), -1) # Eye mark
    cv2.ellipse(img, (120, 90), (5, 2), 0, 0, 360, (100, 0, 100, 255), -1)
    cv2.ellipse(img, (100, 140), (5, 10), 0, 0, 360, (100, 0, 100, 255), -1) # Mouth mark
    save_img(folder, "head.png", img)

    # Torso: Black semi-transparent robe
    img = create_blank_png(250, 400)
    pts = np.array([[50, 0], [200, 0], [240, 400], [10, 400]], np.int32)
    cv2.fillPoly(img, [pts], (20, 20, 20, 220))
    save_img(folder, "torso.png", img)

    # Limbs: Black
    img = create_blank_png(100, 300)
    cv2.line(img, (50, 20), (50, 280), (20, 20, 20, 240), 45)
    save_img(folder, "arm_upper.png", img)
    save_img(folder, "arm_lower.png", img)
    save_img(folder, "leg_upper.png", img)
    save_img(folder, "leg_lower.png", img)

if __name__ == "__main__":
    create_forest_spirit()
    create_shadow_spirit()
