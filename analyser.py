"""Compatibility entry point for the telemetry analyser."""

from Chart import TelemetryChart
from GUI import Analyser
from Session import Session, load_session
from main_analyser import main


if __name__ == "__main__":
    main()


