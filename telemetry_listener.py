import csv
import os
import socket
import struct
import time
from pathlib import Path

from GUI import choose_output_directory

HEADER = struct.Struct("<HBBBBBQfIIBB")   # 29 bytes
CAR = struct.Struct("<HfffBb")            # first 6 values of each car
CAR_SIZE = 60                             # full data of one car
LAP = struct.Struct("<18xf9xB")           # distance and lap number
LAP_SIZE = 50                             # full lap data of one car
LAP_DATA_ID = 2
CAR_TELEMETRY_ID = 6
CSV_COLUMNS = ("lap", "distance", "speed", "throttle", "brake", "gear")


def read_packet_header(data):
    header = HEADER.unpack_from(data)
    packet_id, player = header[5], header[10]
    return packet_id, player


def read_lap_data(data, player):
    offset = HEADER.size + player * LAP_SIZE
    distance, lap = LAP.unpack_from(data, offset)
    return distance, lap


def write_telemetry_row(writer, data, player, lap, distance):
    offset = HEADER.size + player * CAR_SIZE
    speed, throttle, _, brake, _, gear = CAR.unpack_from(data, offset)
    writer.writerow([lap, round(distance, 1), speed, round(throttle, 3), round(brake, 3), gear])


def record_telemetry(sock, writer):
    lap = None
    distance = None

    while True:
        try:
            data, _ = sock.recvfrom(2048)
        except socket.timeout:
            continue

        packet_id, player = read_packet_header(data)
        if packet_id == LAP_DATA_ID:
            distance, new_lap = read_lap_data(data, player)
            if lap is not None and new_lap > lap:
                print(f"--- LAP {lap} FINISHED ---")
            lap = new_lap
        elif packet_id == CAR_TELEMETRY_ID:
            if distance is None or distance < 0:
                continue
            write_telemetry_row(writer, data, player, lap, distance)


def main():
    FOLDER = choose_output_directory()
    circuit_name= input("insert circuit name:")
    type_session = input("insert session type:")
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.bind(("127.0.0.1", 20777))
        sock.settimeout(1.0)
        filename = FOLDER / time.strftime(type_session.upper() + "_" + circuit_name + "_session_%Y%m%d_%H%M%S.csv")
        with open(filename, "w", newline="") as output_file:
            writer = csv.writer(output_file)
            writer.writerow(CSV_COLUMNS)
            print(f"Recording telemetry for circuit: {circuit_name}")
            print(f"Recording to {filename} press Ctrl+C to stop recording.")
            try:
                record_telemetry(sock, writer)
            except KeyboardInterrupt:
                pass

    print(f"Saved {filename}, the file is in the current directory: {os.path.abspath(filename)}")


if __name__ == "__main__":
    main()

