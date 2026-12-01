import os
import numpy as np
import board
import busio
import time
import BlynkLib
import adafruit_ads1x15.ads1115 as ADS
from adafruit_ads1x15.analog_in import AnalogIn
import adafruit_mpu6050
from landslide_detection import DQNAgent

# --- BLYNK CONFIG ---
BLYNK_AUTH = os.environ.get("BLYNK_AUTH")
if not BLYNK_AUTH:
    raise RuntimeError("Set the BLYNK_AUTH environment variable before starting the system.")
blynk = BlynkLib.Blynk(BLYNK_AUTH, server='blynk.cloud', port=80)

# --- HARDWARE SETUP ---
i2c = busio.I2C(board.SCL, board.SDA)
ads = ADS.ADS1115(i2c)
mpu = adafruit_mpu6050.MPU6050(i2c)
rain_chan = AnalogIn(ads, ADS.P0)
soil_chan = AnalogIn(ads, ADS.P1)

# --- RL MODEL SETUP ---
agent = DQNAgent(soil_type="laterite", epsilon=0.0)
agent.load("dqn_weights.npz")

def send_event():
    blynk.log_event("landslide_alert_")   # exact event code
    print("🚨 EVENT TRIGGERED")

evacuation_active = False

print("\n" + "="*60)
print("    INTEGRATED LANDSLIDE AI SYSTEM - PERCENTAGE MODE")
print("    Display: 0-100% | Cloud: Blynk IoT | AI: DQNAgent")
print("="*60 + "\n")

try:
    while True:
        blynk.run()

        # 1. READ RAW HARDWARE DATA
        ax, ay, az = mpu.acceleration
        raw_rain = rain_chan.value
        raw_soil = soil_chan.value

        # 2. NORMALIZATION (Scaling to 0.0 - 1.0 for the AI)
        # Rain scaling: 12000 (Wet) to 26000 (Dry)
        f0 = np.clip((26000 - raw_rain) / 14000, 0, 1)

        # Soil scaling: 10000 (Wet) to 26000 (Dry)
        f4 = np.clip((26000 - raw_soil) / 16000, 0, 1)

        # Motion Logic: Magnitude calculation and Noise Filter
        accel_mag = np.sqrt(ax**2 + ay**2 + az**2)
        motion_val = (accel_mag - 9.8) / 3.0

        # Deadzone filter to remove sensor jitter (idle noise)
        if motion_val < 0.15:
            f8 = 0.0
        else:
            f8 = np.clip(motion_val, 0, 1)

        # 3. CONSTRUCT AI STATE VECTOR
        state = np.array([f0, 0.1, 0.1, 0.1, f4, 0.5, 0.5, 0.0, f8, 0.0, 1, 0, 0, 0, 0], dtype=np.float32)

        # 4. INFERENCE & DEMO SCALING (Heuristic Layer)
        code_raw, _, _, _, risk_raw = agent.infer(state)

        # Heuristic Logic: If saturated, allow motion to trigger alert
        if f0 > 0.7 and f4 > 0.7:
            risk = max(risk_raw, 50.0 + (f8 * 45))
        else:
            risk = risk_raw

        # Define Status labels based on Risk Thresholds
        if risk > 75:
            status_text = "🔴 EVACUATE"
            if not evacuation_active:
                send_event()
            evacuation_active = True
        elif risk > 40:
            status_text = "🟡 WARNING"
            evacuation_active = False
        else:
            status_text = "🟢 SAFE"
            evacuation_active = False

        # 5. SYNC TO BLYNK CLOUD (0-100 Scale)
        blynk.virtual_write(0, round(risk, 1))           # V0: Risk Gauge
        blynk.virtual_write(1, status_text)              # V1: Status Text
        blynk.virtual_write(2, round(f0 * 100, 1))       # V2: Rain %
        blynk.virtual_write(3, round(f4 * 100, 1))       # V3: Soil %

        # 6. TERMINAL OUTPUT
        print(f"Inputs: Rain={f0*100:>3.0f}%  Soil={f4*100:>3.0f}%  Motion={f8*100:>3.0f}% | "
              f"Risk: {risk:>4.1f}% | {status_text}")

        time.sleep(1)

except KeyboardInterrupt:
    print("\n[!] System Standby - Manual Shutdown.")