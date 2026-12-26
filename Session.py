import csv
from dataclasses import dataclass
from math import isfinite


@dataclass
class Session:
    parameters: tuple[str, ...]
    laps: dict[int, dict[str, list[float]]]
    distance_range: tuple[float, float]


def load_session(path):
    with open(path, newline="", encoding="utf-8-sig") as source:
        reader = csv.DictReader(source)
        fields = reader.fieldnames or []
        if not {"lap", "distance"}.issubset(fields):
            raise ValueError("The CSV must include lap and distance columns.")

        parameters = tuple(name 
                           for name in fields 
                            if name not in ("lap", "distance"))
        if not parameters:
            raise ValueError("The CSV contains no telemetry parameters.")

        laps = {}
        max_distance = 0.0
        for row in reader:
            try:
                lap = int(row["lap"])
                distance = float(row["distance"])
                if not isfinite(distance):
                    raise ValueError("Distance must be finite.")
                values = [float(row[name]) if row[name] else float("nan")
                          for name in parameters]
            except (TypeError, ValueError) as error:
                raise ValueError(f"Invalid telemetry on CSV line {reader.line_num}.") from error

            if lap not in laps:
                laps[lap] = {name: [] for name in ("distance", *parameters)}
            laps[lap]["distance"].append(distance)
            for name, value in zip(parameters, values):
                laps[lap][name].append(value)
            max_distance = max(max_distance, distance)

    if not laps:
        raise ValueError("The CSV contains no telemetry samples.")
    return Session(parameters, laps, (0.0, max_distance))
