import serial
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

# --- Configuration ---
SERIAL_PORT = 'COM7'  # Change this to your microcontroller's port
BAUD_RATE = 9600
MAX_DATA_POINTS = 1000 # How many points to display on the graph

# --- Global Variables ---
# Create a serial object
ser = serial.Serial(SERIAL_PORT, BAUD_RATE)
# Create a list to store data
data_points = []

# --- Setup the Plot ---
fig, ax = plt.subplots()
ax.set_title('Real-Time Sensor Data')
ax.set_xlabel('Time (samples)')
ax.set_ylabel('Sensor Value')
# Create an empty line object to update later
line, = ax.plot([], [])

# This function is called repeatedly by FuncAnimation
def update(frame):
    try:
        # Read a line from the serial port and decode it
        line_data = ser.readline().decode('utf-8').strip()
        
        # Convert the string to a number and add to our list
        if line_data: # Make sure we got some data
            value = float(line_data)
            data_points.append(value)
            
            # Limit the number of data points to display (creates a sliding window)
            if len(data_points) > MAX_DATA_POINTS:
                data_points.pop(0)

            # Update the plot data
            line.set_data(range(len(data_points)), data_points)
            
            # Re-scale the axes
            ax.relim()
            ax.autoscale_view()
            
    except (serial.SerialException, ValueError) as e:
        print(f"Error reading from serial port: {e}")
        # Optionally, you could try to close and reopen the port here

    return line,

# Create the animation
# interval is the delay between frames in milliseconds
ani = FuncAnimation(fig, update, blit=True, interval=50, cache_frame_data=False)

# Show the plot
plt.show()

# Important: Close the serial port when the plot is closed
ser.close()