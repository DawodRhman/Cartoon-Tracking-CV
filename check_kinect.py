import ctypes
import sys
import time

try:
    from PyKinectV2 import *
except ImportError:
    print("Error: PyKinectV2 module not found.")
    sys.exit(1)

def check_kinect():
    print("--- Kinect v2 Diagnostic Tool ---")
    
    # 1. Load Driver
    try:
        kinect20 = ctypes.WinDLL('Kinect20')
        print("[PASS] Kinect20.dll loaded successfully.")
    except Exception as e:
        print(f"[FAIL] Could not load Kinect20.dll: {e}")
        print("       Please install Kinect for Windows SDK v2.0")
        return

    # 2. Get Sensor
    sensor = ctypes.POINTER(IKinectSensor)()
    hres = kinect20.GetDefaultKinectSensor(ctypes.byref(sensor))
    if hres != 0:
        print(f"[FAIL] GetDefaultKinectSensor failed. HRESULT: {hex(hres)}")
        return
    print("[PASS] Acquired Default Kinect Sensor.")

    # 3. Open Sensor
    hres = sensor.Open()
    if hres != 0:
        print(f"[FAIL] Sensor.Open() failed. HRESULT: {hex(hres)}")
        return
    print("[PASS] Sensor Opened.")

    # 4. Check Availability Loop
    print("\nChecking sensor availability (waiting 10 seconds)...")
    print("Please ensure:")
    print("  1. The Kinect Power Adapter is plugged into a wall outlet.")
    print("  2. The USB cable is plugged into a BLUE (USB 3.0) port.")
    print("  3. The white Xbox logo light on the Kinect is ON.")
    
    for i in range(10):
        # is_available = ctypes.c_bool()
        # sensor.get_IsAvailable(ctypes.byref(is_available))
        
        if sensor.IsAvailable:
            print(f"\n[SUCCESS] Sensor is AVAILABLE! (Attempt {i+1})")
            
            # Get ID
            # uid = (ctypes.c_ushort * 256)()
            # sensor.get_UniqueKinectId(256, uid)
            try:
                uid_str = sensor.UniqueKinectId
                print(f"          Kinect ID: {uid_str}")
            except:
                print("          Kinect ID: (Unknown)")
            
            # Check Capabilities
            # caps = ctypes.c_ulong()
            # sensor.get_KinectCapabilities(ctypes.byref(caps))
            try:
                print(f"          Capabilities Flag: {sensor.KinectCapabilities}")
            except:
                pass
            break
        else:
            sys.stdout.write(".")
            sys.stdout.flush()
            time.sleep(1)
    else:
        print("\n\n[FAIL] Sensor reported 'Not Available' for 10 seconds.")
        print("       This usually means the Kinect is not getting enough power")
        print("       or the USB connection is unstable.")

    sensor.Close()

if __name__ == "__main__":
    check_kinect()
