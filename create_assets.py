import cv2
import numpy as np
import os

OUTPUT_DIR = r"C:\users\user\Desktop\motion tracking\assets\goku"

def create_transparent_image(width, height):
    # Create BGRA image (4 channels), initialized to transparent
    img = np.zeros((height, width, 4), dtype=np.uint8)
    return img

def save_img(name, img):
    path = os.path.join(OUTPUT_DIR, name)
    cv2.imwrite(path, img)
    print(f"Saved {path}")

# Colors
SKIN = (180, 200, 255, 255)
ORANGE = (0, 140, 255, 255)
BLUE = (255, 0, 0, 255)
BLACK = (20, 20, 20, 255)
YELLOW = (0, 255, 255, 255) # Super Saiyan

def draw_head(is_ssj=False):
    W, H = 200, 250
    img = create_transparent_image(W, H)
    center = (W//2, H//2 + 40)
    
    # Hair
    hair_color = YELLOW if is_ssj else BLACK
    # Spikes
    pts = np.array([[W//2, H//2-20], [W//2-60, H//2-80], [W//2+60, H//2-80]], np.int32)
    # Big top spikes
    cv2.fillPoly(img, [np.array([[W//2, H//2], [W//2-40, 10], [W//2+40, 10]])], hair_color)
    cv2.fillPoly(img, [np.array([[W//2-30, H//2], [W//2-90, 40], [W//2-20, 60]])], hair_color)
    cv2.fillPoly(img, [np.array([[W//2+30, H//2], [W//2+90, 40], [W//2+20, 60]])], hair_color)
    
    # Face
    cv2.circle(img, center, 50, SKIN, -1)
    
    # Eyes
    cv2.line(img, (center[0]-20, center[1]-10), (center[0]-5, center[1]-5), (0,0,0,255), 3)
    cv2.line(img, (center[0]+20, center[1]-10), (center[0]+5, center[1]-5), (0,0,0,255), 3)
    
    save_img("head_ssj.png" if is_ssj else "head.png", img)

def draw_torso():
    W, H = 200, 300
    img = create_transparent_image(W, H)
    
    # Orange Gi
    pts = np.array([[50, 20], [150, 20], [130, 280], [70, 280]], np.int32)
    cv2.fillPoly(img, [pts], ORANGE)
    
    # Blue Sash
    cv2.rectangle(img, (65, 200), (135, 240), BLUE, -1)
    
    # Blue Undershirt V
    cv2.fillPoly(img, [np.array([[50, 20], [150, 20], [100, 100]])], BLUE)
    cv2.fillPoly(img, [np.array([[60, 20], [140, 20], [100, 80]])], SKIN) # Neck skin
    
    save_img("torso.png", img)

def draw_limb(name, color, w=60, h=150, wristband=False, boot=False):
    img = create_transparent_image(w, h)
    
    # Main limb
    cv2.rectangle(img, (10, 10), (w-10, h-10), color, -1)
    
    if wristband:
        cv2.rectangle(img, (5, h-40), (w-5, h-10), BLUE, -1)
    
    if boot:
        cv2.rectangle(img, (5, h-60), (w-5, h-5), BLUE, -1)
        cv2.line(img, (w//2, h-60), (w//2, h-5), ORANGE, 2) # Detail
        
    save_img(name, img)

if __name__ == "__main__":
    draw_head(is_ssj=False)
    draw_head(is_ssj=True)
    draw_torso()
    draw_limb("arm_upper.png", SKIN, 60, 150)
    draw_limb("arm_lower.png", SKIN, 50, 150, wristband=True)
    draw_limb("leg_upper.png", ORANGE, 70, 180)
    draw_limb("leg_lower.png", ORANGE, 60, 180, boot=True)
