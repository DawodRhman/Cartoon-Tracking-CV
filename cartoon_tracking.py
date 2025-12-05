import cv2
import numpy as np
from ultralytics import YOLO
import sys
import math
import os
import random
import time

ASSET_BASE = r"C:\users\user\Desktop\motion tracking\assets"

# Load Assets
assets = {
    'goku': {},
    'alien1': {},
    'alien2': {}
}

def load_assets():
    # Goku
    goku_path = os.path.join(ASSET_BASE, "goku")
    names = ["head", "head_ssj", "torso", "arm_upper", "arm_lower", "leg_upper", "leg_lower"]
    for name in names:
        path = os.path.join(goku_path, f"{name}.png")
        if os.path.exists(path):
            assets['goku'][name] = cv2.imread(path, cv2.IMREAD_UNCHANGED)
    
    # Alien 1 (Forest Spirit)
    alien1_path = os.path.join(ASSET_BASE, "aliens", "type1")
    names_alien = ["head", "torso", "arm_upper", "arm_lower", "leg_upper", "leg_lower"]
    for name in names_alien:
        path = os.path.join(alien1_path, f"{name}.png")
        if os.path.exists(path):
            assets['alien1'][name] = cv2.imread(path, cv2.IMREAD_UNCHANGED)

    # Alien 2 (Shadow Spirit)
    alien2_path = os.path.join(ASSET_BASE, "aliens", "type2")
    for name in names_alien:
        path = os.path.join(alien2_path, f"{name}.png")
        if os.path.exists(path):
            assets['alien2'][name] = cv2.imread(path, cv2.IMREAD_UNCHANGED)

def cartoonize_image(img):
    # 1. Edges
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    gray = cv2.medianBlur(gray, 5)
    edges = cv2.adaptiveThreshold(gray, 255, cv2.ADAPTIVE_THRESH_MEAN_C, cv2.THRESH_BINARY, 9, 9)
    
    # 2. Color
    color = cv2.bilateralFilter(img, 9, 300, 300)
    
    # 3. Combine
    cartoon = cv2.bitwise_and(color, color, mask=edges)
    return cartoon

def overlay_image(bg_img, fg_img, center, angle, scale_w, scale_h):
    """
    Overlays a transparent PNG (fg_img) onto bg_img.
    center: (x, y) position on bg_img
    angle: rotation in degrees
    scale_w, scale_h: target size
    """
    if fg_img is None: return

    h, w = fg_img.shape[:2]
    
    # 1. Scale
    try:
        fg_img = cv2.resize(fg_img, (int(scale_w), int(scale_h)))
    except:
        return # Scale too small
        
    h, w = fg_img.shape[:2]

    # 2. Rotate
    M = cv2.getRotationMatrix2D((w//2, h//2), angle, 1.0)
    cos = np.abs(M[0, 0])
    sin = np.abs(M[0, 1])
    nW = int((h * sin) + (w * cos))
    nH = int((h * cos) + (w * sin))
    M[0, 2] += (nW / 2) - w // 2
    M[1, 2] += (nH / 2) - h // 2
    fg_img = cv2.warpAffine(fg_img, M, (nW, nH))
    
    h, w = fg_img.shape[:2]
    
    # 3. Place on Background
    x = int(center[0] - w//2)
    y = int(center[1] - h//2)
    
    # Bounds checking
    if x < 0: x = 0
    if y < 0: y = 0
    if x+w > bg_img.shape[1]: w = bg_img.shape[1] - x
    if y+h > bg_img.shape[0]: h = bg_img.shape[0] - y
    
    if w <= 0 or h <= 0: return

    # Alpha Blending
    alpha_s = fg_img[:h, :w, 3] / 255.0
    alpha_l = 1.0 - alpha_s

    for c in range(0, 3):
        bg_img[y:y+h, x:x+w, c] = (alpha_s * fg_img[:h, :w, c] +
                                   alpha_l * bg_img[y:y+h, x:x+w, c])

def get_angle(p1, p2):
    return math.degrees(math.atan2(p2[1] - p1[1], p2[0] - p1[0])) - 90

def dist(p1, p2):
    return math.sqrt((p1[0]-p2[0])**2 + (p1[1]-p2[1])**2)

def run_cartoon_tracking():
    print("Loading Assets...")
    load_assets()
    
    print("Initializing YOLOv8 Pose Model...")
    try:
        model = YOLO('yolov8n-pose.pt')
    except Exception as e:
        print(f"Error loading model: {e}")
        return

    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Could not open webcam.")
        return

    print("Starting Motion Tracking (Alien/Goku Mode)...")
    print("Press 'q' to quit.")
    print("Press 'b' to toggle Black Background")
    print("Press 'c' to toggle Cartoon Background")

    cv2.namedWindow('Goku Motion Tracking', cv2.WINDOW_NORMAL)
    cv2.setWindowProperty('Goku Motion Tracking', cv2.WND_PROP_FULLSCREEN, cv2.WINDOW_FULLSCREEN)

    use_black_background = False
    use_cartoon_bg = True
    
    # Effect State: { track_id: {'state': 'IDLE', 'charge_start': 0, 'firing_end': 0, 'last_fireball': 0, 'prev_wrists': None, 'on_fire_until': 0} }
    effect_state = {}
    projectiles = [] # List of {pos: [x,y], vel: [vx,vy], color: (r,g,b), shooter_id: int}

    while True:
        ret, frame = cap.read()
        if not ret:
            break
        
        current_time = time.time()

        # Use track() to get persistent IDs
        results = model.track(frame, persist=True, verbose=False)
        
        if use_black_background:
            display_frame = np.zeros_like(frame)
        elif use_cartoon_bg:
            display_frame = cartoonize_image(frame)
        else:
            display_frame = frame.copy()

        # Update Projectiles
        new_projectiles = []
        for p in projectiles:
            p['pos'][0] += p['vel'][0]
            p['pos'][1] += p['vel'][1]
            # Draw
            cv2.circle(display_frame, (int(p['pos'][0]), int(p['pos'][1])), 15, p['color'], -1)
            cv2.circle(display_frame, (int(p['pos'][0]), int(p['pos'][1])), 10, (255, 255, 255), -1)
            # Remove if out of bounds
            if 0 <= p['pos'][0] < display_frame.shape[1] and 0 <= p['pos'][1] < display_frame.shape[0]:
                new_projectiles.append(p)
        projectiles = new_projectiles

        for result in results:
            if result.keypoints is not None and result.boxes is not None and result.boxes.id is not None:
                # Get IDs and Keypoints
                ids = result.boxes.id.cpu().numpy().astype(int)
                keypoints_list = result.keypoints.data
                boxes_list = result.boxes.xyxy.cpu().numpy()
                
                for i, person_kpts in enumerate(keypoints_list):
                    keypoints = person_kpts.cpu().numpy()
                    track_id = ids[i]
                    bbox = boxes_list[i]
                    
                    # Initialize effect state
                    if track_id not in effect_state:
                        effect_state[track_id] = {
                            'state': 'IDLE', 
                            'charge_start': 0, 
                            'firing_end': 0,
                            'last_fireball': 0,
                            'prev_wrists': None,
                            'on_fire_until': 0
                        }
                    
                    state = effect_state[track_id]

                    # Check for Projectile Collisions
                    x1, y1, x2, y2 = bbox
                    for p in projectiles[:]:
                        px, py = p['pos']
                        if x1 < px < x2 and y1 < py < y2:
                            if p.get('shooter_id') != track_id:
                                # HIT!
                                state['on_fire_until'] = current_time + 3.0
                                if p in projectiles: projectiles.remove(p)

                    # Assign character based on ID
                    char_type_idx = track_id % 3
                    if char_type_idx == 1:
                        char_type = 'goku'
                    elif char_type_idx == 2:
                        char_type = 'alien1'
                    else:
                        char_type = 'alien2'

                    if len(keypoints) > 0:
                        # Check for Super Saiyan Pose (Only for Goku)
                        is_super_saiyan = False
                        if char_type == 'goku':
                            # 1. Super Saiyan Trigger
                            if (keypoints[5][2] > 0.5 and keypoints[6][2] > 0.5 and
                                keypoints[9][2] > 0.5 and keypoints[10][2] > 0.5):
                                l_sh_y = keypoints[5][1]
                                r_sh_y = keypoints[6][1]
                                l_wr_y = keypoints[9][1]
                                r_wr_y = keypoints[10][1]
                                if l_wr_y < l_sh_y and r_wr_y < r_sh_y:
                                    is_super_saiyan = True
                            
                            # 2. Combat Logic
                            l_wr = keypoints[9][:2]
                            r_wr = keypoints[10][:2]
                            l_sh = keypoints[5][:2]
                            r_sh = keypoints[6][:2]
                            
                            # Distance checks
                            d_wrists = dist(l_wr, r_wr)
                            shoulder_width = dist(l_sh, r_sh) if (keypoints[5][2]>0.5 and keypoints[6][2]>0.5) else 100
                            
                            is_hands_close = d_wrists < shoulder_width * 0.8
                            
                            # State Machine
                            if is_hands_close:
                                if state['state'] != 'CHARGING' and state['state'] != 'FIRING_BEAM':
                                    state['state'] = 'CHARGING'
                                    state['charge_start'] = current_time
                            else:
                                # Hands separated
                                if state['state'] == 'CHARGING':
                                    charge_dur = current_time - state['charge_start']
                                    # If charged for > 1.5 sec, fire beam
                                    if charge_dur > 1.5:
                                        state['state'] = 'FIRING_BEAM'
                                        state['firing_end'] = current_time + 3.0 # 3 sec beam
                                    else:
                                        state['state'] = 'IDLE'
                                
                                elif state['state'] == 'FIRING_BEAM':
                                    if current_time > state['firing_end']:
                                        state['state'] = 'IDLE'
                                
                                else:
                                    # IDLE - Check for Rapid Fire (Throwing Gesture)
                                    if state['prev_wrists']:
                                        prev_lw, prev_rw = state['prev_wrists']
                                        
                                        # Velocity check
                                        v_lw = dist(l_wr, prev_lw)
                                        v_rw = dist(r_wr, prev_rw)
                                        
                                        if current_time - state['last_fireball'] > 0.2: # Cooldown
                                            speed_thresh = 40
                                            # Check Left Hand Throw
                                            if v_lw > speed_thresh and dist(l_wr, l_sh) > dist(prev_lw, l_sh) + 10:
                                                # Fire from Left
                                                dx, dy = l_wr[0] - l_sh[0], l_wr[1] - l_sh[1]
                                                mag = math.sqrt(dx*dx + dy*dy)
                                                if mag > 0:
                                                    vel = [dx/mag * 30, dy/mag * 30]
                                                    projectiles.append({'pos': list(l_wr), 'vel': vel, 'color': (0, 165, 255), 'shooter_id': track_id}) # Orange
                                                    state['last_fireball'] = current_time
                                            
                                            # Check Right Hand Throw
                                            elif v_rw > speed_thresh and dist(r_wr, r_sh) > dist(prev_rw, r_sh) + 10:
                                                # Fire from Right
                                                dx, dy = r_wr[0] - r_sh[0], r_wr[1] - r_sh[1]
                                                mag = math.sqrt(dx*dx + dy*dy)
                                                if mag > 0:
                                                    vel = [dx/mag * 30, dy/mag * 30]
                                                    projectiles.append({'pos': list(r_wr), 'vel': vel, 'color': (0, 165, 255), 'shooter_id': track_id})
                                                    state['last_fireball'] = current_time

                            state['prev_wrists'] = (l_wr, r_wr)

                        draw_character(display_frame, keypoints, char_type, is_super_saiyan)
                        
                        # Draw Effects
                        if char_type == 'goku':
                            draw_effects(display_frame, keypoints, state, current_time)
                        
                        # Draw Fire Damage
                        if current_time < state['on_fire_until']:
                            draw_fire_damage(display_frame, keypoints)

        cv2.imshow('Goku Motion Tracking', display_frame)

        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            break
        elif key == ord('b'):
            use_black_background = not use_black_background
        elif key == ord('c'):
            use_cartoon_bg = not use_cartoon_bg

    cap.release()
    cv2.destroyAllWindows()

def draw_character(img, kpts, char_type, is_super_saiyan):
    current_assets = assets[char_type]
    
    def pt(index):
        if index >= len(kpts) or kpts[index][2] < 0.5: return None
        return (int(kpts[index][0]), int(kpts[index][1]))

    # Keypoints
    nose = pt(0)
    l_sh, r_sh = pt(5), pt(6)
    l_el, r_el = pt(7), pt(8)
    l_wr, r_wr = pt(9), pt(10)
    l_hip, r_hip = pt(11), pt(12)
    l_kn, r_kn = pt(13), pt(14)
    l_ank, r_ank = pt(15), pt(16)

    # Helper to draw a limb segment
    def draw_segment(p1, p2, asset_name, width_mult=1.0):
        if p1 and p2:
            center = ((p1[0]+p2[0])//2, (p1[1]+p2[1])//2)
            angle = get_angle(p1, p2)
            length = dist(p1, p2)
            overlay_image(img, current_assets.get(asset_name), center, -angle, length * 0.5 * width_mult, length * 1.2)

    # Draw Body Parts (Order matters for layering)
    
    # Legs
    draw_segment(l_hip, l_kn, "leg_upper", 0.8)
    draw_segment(l_kn, l_ank, "leg_lower", 0.7)
    draw_segment(r_hip, r_kn, "leg_upper", 0.8)
    draw_segment(r_kn, r_ank, "leg_lower", 0.7)

    # Torso
    if l_sh and r_sh and l_hip and r_hip:
        center_x = (l_sh[0] + r_sh[0] + l_hip[0] + r_hip[0]) // 4
        center_y = (l_sh[1] + r_sh[1] + l_hip[1] + r_hip[1]) // 4
        torso_h = dist(((l_sh[0]+r_sh[0])//2, (l_sh[1]+r_sh[1])//2), ((l_hip[0]+r_hip[0])//2, (l_hip[1]+r_hip[1])//2))
        torso_w = dist(l_sh, r_sh)
        overlay_image(img, current_assets.get("torso"), (center_x, center_y), 0, torso_w * 2.5, torso_h * 1.5)

    # Arms
    draw_segment(l_sh, l_el, "arm_upper", 0.6)
    draw_segment(l_el, l_wr, "arm_lower", 0.5)
    draw_segment(r_sh, r_el, "arm_upper", 0.6)
    draw_segment(r_el, r_wr, "arm_lower", 0.5)

    # Head
    if nose:
        head_key = "head"
        if char_type == 'goku' and is_super_saiyan:
            head_key = "head_ssj"
            
        # Estimate head size based on shoulder width if available, else default
        size = 100
        if l_sh and r_sh:
            size = dist(l_sh, r_sh) * 1.2
        overlay_image(img, current_assets.get(head_key), nose, 0, size, size * 1.2)

def draw_effects(img, kpts, state, current_time):
    status = state['state']
    
    l_wr = (int(kpts[9][0]), int(kpts[9][1]))
    r_wr = (int(kpts[10][0]), int(kpts[10][1]))
    center = ((l_wr[0]+r_wr[0])//2, (l_wr[1]+r_wr[1])//2)
    
    if status == 'CHARGING':
        # Draw Energy Ball Growing
        duration = current_time - state['charge_start']
        # Max size at 5 seconds
        progress = min(duration / 5.0, 1.0)
        
        base_radius = int(progress * 100) # Max radius 100
        jitter = random.randint(-5, 5)
        radius = max(10, base_radius + jitter)
        
        color_core = (255, 255, 255)
        color_outer = (255, 200, 0) # Cyan/Blue
        
        # Glow
        cv2.circle(img, center, radius + 20, color_outer, -1)
        cv2.circle(img, center, radius, color_core, -1)
        
        # Lightning sparks
        num_sparks = int(progress * 10) + 2
        for _ in range(num_sparks):
            off_x = random.randint(-radius, radius)
            off_y = random.randint(-radius, radius)
            cv2.line(img, center, (center[0]+off_x, center[1]+off_y), color_outer, 2)

    elif status == 'FIRING_BEAM':
        # BEAM!
        # Body center
        l_sh = (int(kpts[5][0]), int(kpts[5][1]))
        r_sh = (int(kpts[6][0]), int(kpts[6][1]))
        body_center = ((l_sh[0]+r_sh[0])//2, (l_sh[1]+r_sh[1])//2)
        
        dx = center[0] - body_center[0]
        dy = center[1] - body_center[1]
        
        angle = math.atan2(dy, dx)
        
        # Draw thick line
        beam_len = 2000
        end_x = int(center[0] + math.cos(angle) * beam_len)
        end_y = int(center[1] + math.sin(angle) * beam_len)
        
        # Beam Core
        cv2.line(img, center, (end_x, end_y), (255, 255, 255), 60)
        # Beam Outer
        cv2.line(img, center, (end_x, end_y), (255, 200, 0), 100)
        # Big flash at hands
        cv2.circle(img, center, 100, (255, 255, 255), -1)

def draw_fire_damage(img, kpts):
    # Draw flames on torso/head
    l_sh = (int(kpts[5][0]), int(kpts[5][1]))
    r_sh = (int(kpts[6][0]), int(kpts[6][1]))
    l_hip = (int(kpts[11][0]), int(kpts[11][1]))
    r_hip = (int(kpts[12][0]), int(kpts[12][1]))
    
    if l_sh[0] == 0: return # Invalid keypoints
    
    center_x = (l_sh[0] + r_sh[0] + l_hip[0] + r_hip[0]) // 4
    center_y = (l_sh[1] + r_sh[1] + l_hip[1] + r_hip[1]) // 4
    
    # Random flames
    for _ in range(10):
        fx = center_x + random.randint(-40, 40)
        fy = center_y + random.randint(-60, 60)
        radius = random.randint(5, 15)
        color = (0, random.randint(100, 200), 255) # Orange/Red
        cv2.circle(img, (fx, fy), radius, color, -1)

if __name__ == "__main__":
    run_cartoon_tracking()
