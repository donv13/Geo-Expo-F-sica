import serial
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation
import numpy as np
from collections import deque
import threading, time, math, random

# --- Configuration ---
SERIAL_PORT = 'COM7'  # Change this to your microcontroller's port
BAUD_RATE = 9600
MAX_DATA_POINTS = 1000  # How many points to display on the graph
UPDATE_INTERVAL = 50    # milliseconds between updates

# --- Global Variables ---
try:
    # Create a serial object with timeout
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=0.1)
    #ser = serial.serial_for_url('loop://', baudrate=9600, timeout=0.1)
    print(f"Connected to {SERIAL_PORT} at {BAUD_RATE} baud")
except serial.SerialException as e:
    print(f"Error opening serial port: {e}")
    exit(1)

# Use deque for better performance with fixed-size sliding window
data_points = deque(maxlen=MAX_DATA_POINTS)
x_data = deque(maxlen=MAX_DATA_POINTS)
sample_count = 0

# --- Setup the Plot ---
fig, ax = plt.subplots(figsize=(12, 6))
ax.set_title('Real-Time Sensor Data', fontsize=14)
ax.set_xlabel('Sample Number')
ax.set_ylabel('Sensor Value')
ax.grid(True, alpha=0.3)

# Create line object
line, = ax.plot([], [], 'b-', linewidth=1.5)

# Set initial axis limits (adjust based on your expected data range)
ax.set_xlim(0, MAX_DATA_POINTS)
ax.set_ylim(0, 1024)  # Adjust based on your sensor range (e.g., 0-1023 for 10-bit ADC)

# Variables for dynamic scaling
y_min, y_max = float('inf'), float('-inf')
scale_counter = 0
SCALE_UPDATE_FREQUENCY = 20  # Update scale every N frames

def update(frame):
    global sample_count, y_min, y_max, scale_counter
    
    try:
        # Try to read data (non-blocking due to timeout)
        if ser.in_waiting > 0:  # Check if data is available
            line_data = ser.readline().decode('utf-8').strip()
            
            if line_data:  # Make sure we got some data
                try:
                    value = float(line_data)
                    
                    # Add data to collections
                    data_points.append(value)
                    x_data.append(sample_count)
                    sample_count += 1
                    
                    # Update min/max for scaling
                    y_min = min(y_min, value)
                    y_max = max(y_max, value)
                    
                    # Update plot data
                    line.set_data(list(x_data), list(data_points))
                    
                    # Update x-axis limits to create sliding window effect
                    if len(x_data) >= MAX_DATA_POINTS:
                        ax.set_xlim(x_data[0], x_data[-1])
                    
                    # Update y-axis limits periodically for better performance
                    scale_counter += 1
                    if scale_counter >= SCALE_UPDATE_FREQUENCY:
                        if y_min != float('inf') and y_max != float('-inf'):
                            margin = (y_max - y_min) * 0.1  # 10% margin
                            ax.set_ylim(y_min - margin, y_max + margin)
                        scale_counter = 0
                        
                except ValueError:
                    print(f"Invalid data received: {line_data}")
                    
    except serial.SerialException as e:
        print(f"Serial communication error: {e}")
        
    except Exception as e:
        print(f"Unexpected error: {e}")
    
    return line,

# Create the animation
ani = FuncAnimation(
    fig, 
    update, 
    blit=True, 
    interval=UPDATE_INTERVAL, 
    cache_frame_data=False,
    repeat=False
)

# Add some styling
plt.tight_layout()
"""
def fake_sensor_writer():
    t = 0
    while True:
        # Simulación: onda senoidal con ruido
        value = 512 + 200 * math.sin(t * 0.1) + random.uniform(-20, 20)
        ser.write(f"{value}\n".encode('utf-8'))  # escribe al "puerto"
        t += 1
        time.sleep(0.1)  # 100 ms entre lecturas (~10 Hz)

threading.Thread(target=fake_sensor_writer, daemon=True).start()
"""
# Show the plot
try:
    plt.show()
except KeyboardInterrupt:
    print("Plot closed by user")
finally:
    # Important: Close the serial port when done
    if ser.is_open:
        ser.close()
        print("Serial port closed")

print("Program ended")
