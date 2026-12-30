import socket
import struct
from collections import deque

import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

PORT = 20777
HEADER_SIZE = 29
CAR_SIZE = 60
PEDALS = struct.Struct("<2xf4xf")  # skip speed, throttle, skip steer, brake 
SAMPLES = 600  # 10 s at 60 Hz

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(("127.0.0.1", PORT)) 
sock.setblocking(False) ## setblocking is False to avoid blocking the main thread when reading packets

throttle = deque([0] * SAMPLES, maxlen=SAMPLES) ## create a deque to store the last 10 seconds of throttle and brake data
brake = deque([0] * SAMPLES, maxlen=SAMPLES)
seconds = [(i - SAMPLES + 1) / 60 for i in range(SAMPLES)]

 
def read_packets():
    while True:
        try:
            data = sock.recv(2048)
        except BlockingIOError:
            return
        if data[6] == 6:  # car telemetry
            offset = HEADER_SIZE + data[27] * CAR_SIZE
            t, b = PEDALS.unpack_from(data, offset)
            throttle.append(t * 100)
            brake.append(b * 100)


fig, ax = plt.subplots()
ax.set_xlim(seconds[0], 0)
ax.set_ylim(-5, 105)
ax.set_xlabel("seconds")
ax.set_ylabel("%")
throttle_line, = ax.plot(seconds, throttle, color="green", label="throttle")
brake_line, = ax.plot(seconds, brake, color="red", label="brake")
ax.legend(loc="upper left")


def update(frame):
    read_packets()
    throttle_line.set_ydata(throttle)
    brake_line.set_ydata(brake)
    return throttle_line, brake_line


animation = FuncAnimation(fig, update, interval=33, blit=True, cache_frame_data=False)
plt.show()