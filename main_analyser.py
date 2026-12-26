import argparse
import csv
import tkinter as tk
from tkinter import filedialog, messagebox

from GUI import Analyser
from Session import load_session


def main():
    parser = argparse.ArgumentParser(description="Compare telemetry laps by distance.")
    parser.add_argument("csv", nargs="?", help="Telemetry CSV file")
    args = parser.parse_args()
    root = tk.Tk()
    root.withdraw()
    path = args.csv or filedialog.askopenfilename(parent=root, title="Open telemetry CSV",filetypes=[("CSV files", "*.csv"), ("All files", "*.*")])
    if not path:
        root.destroy()
        return
    try:
        session = load_session(path)
    except (OSError, ValueError, csv.Error) as error:
        messagebox.showerror("Open telemetry CSV", str(error), parent=root)
        root.destroy()
        return
    root.title("Telemetry analyser")
    root.geometry("1000x600")
    root.minsize(620, 340)
    app = Analyser(root, session)
    root.deiconify()
    root.mainloop()


if __name__ == "__main__":
    main()
