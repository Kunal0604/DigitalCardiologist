"""
Interactive Waveform Demo
Visualizes physiological waveforms (ECG, Arterial BP) in real-time.
Shows how they respond to drug interventions.
"""

import matplotlib.pyplot as plt
import matplotlib.animation as animation
import numpy as np
from collections import deque
from simulation.patient import PatientProfiler
from simulation.generator import create_simulation_generator

# Configuration
WINDOW_SIZE = 5.0  # seconds to display
UPDATE_INTERVAL = 50  # ms (20 Hz refresh)
SIM_DT = 1.0 / 60.0  # 1 second simulation steps

# Initialize Simulation
patient = PatientProfiler.create_profile(
    age=50, gender="Male", height=175, weight=80,
    history_high_bp=True
)
sim = create_simulation_generator(patient, dt=SIM_DT)

# Data buffers for plotting
# We'll store raw waveform points
max_samples_art = int(WINDOW_SIZE * 125)  # 125 Hz
max_samples_ecg = int(WINDOW_SIZE * 250)  # 250 Hz

art_time_buffer = deque(maxlen=max_samples_art)
art_pres_buffer = deque(maxlen=max_samples_art)
ecg_time_buffer = deque(maxlen=max_samples_ecg)
ecg_volt_buffer = deque(maxlen=max_samples_ecg)

# Global state for current time
current_sim_time = 0.0

def update(frame):
    global current_sim_time
    
    # Run simulation step with waveform request
    # We'll simulate 1 second of data per update (accelerated time for demo)
    # In a real app, you'd sync this better
    
    # Example: Apply Norepinephrine at t=10s
    inputs = {'get_waveforms': True}
    if 10.0 <= current_sim_time <= 10.2:
        print("!!! Administering Norepinephrine !!!")
        inputs['drugs'] = {'norepinephrine': 0.5}
    elif 20.0 <= current_sim_time <= 20.2:
        print("!!! Administering Nitroglycerin !!!")
        inputs['drugs'] = {'nitroglycerin': 0.5}
        
    output = sim.send(inputs)
    current_sim_time = output.time
    
    # Update buffers
    if output.arterial_waveform_time:
        # Shift time to be continuous
        t_start = (output.time * 60.0) - 1.0  # Convert min to sec and align to start of step
        
        # Arterial (125 Hz)
        t_art = np.array(output.arterial_waveform_time) + t_start
        art_time_buffer.extend(t_art)
        art_pres_buffer.extend(output.arterial_waveform_pressure)
        
        # ECG (250 Hz)
        t_ecg = np.array(output.ecg_waveform_time) + t_start
        ecg_time_buffer.extend(t_ecg)
        ecg_volt_buffer.extend(output.ecg_waveform_voltage)
    
    # Update plots
    line_art.set_data(art_time_buffer, art_pres_buffer)
    line_ecg.set_data(ecg_time_buffer, ecg_volt_buffer)
    
    # Adjust x-axis to scroll
    if len(art_time_buffer) > 0:
        latest_t = art_time_buffer[-1]
        ax_art.set_xlim(latest_t - WINDOW_SIZE, latest_t)
        ax_ecg.set_xlim(latest_t - WINDOW_SIZE, latest_t)
        
        # Update text info
        info_text.set_text(
            f"Time: {output.time:.1f} min\n"
            f"BP: {output.sbp:.0f}/{output.dbp:.0f} ({output.map:.0f})\n"
            f"HR: {output.hr:.0f} bpm\n"
            f"CO: {output.co:.1f} L/min"
        )

    
    return line_art, line_ecg, info_text

# Setup Plot
fig, (ax_ecg, ax_art) = plt.subplots(2, 1, figsize=(10, 8), sharex=True)
plt.subplots_adjust(right=0.8)

# ECG Plot
line_ecg, = ax_ecg.plot([], [], 'g-', lw=1)
ax_ecg.set_title("ECG (Lead II)")
ax_ecg.set_ylabel("Voltage (mV)")
ax_ecg.set_ylim(-0.5, 1.5)
ax_ecg.grid(True, alpha=0.3)

# Arterial Plot
line_art, = ax_art.plot([], [], 'r-', lw=1)
ax_art.set_title("Arterial Pressure")
ax_art.set_ylabel("Pressure (mmHg)")
ax_art.set_xlabel("Time (s)")
ax_art.set_ylim(40, 200)
ax_art.grid(True, alpha=0.3)

# Info Box
info_text = fig.text(0.82, 0.5, "", fontsize=12, family='monospace')

print("Starting Waveform Demo...")
print("Close the window to stop.")

# Start Animation
# Initialize with first data point
next(sim)

ani = animation.FuncAnimation(
    fig, update, interval=100, blit=False, cache_frame_data=False
)

plt.show()
