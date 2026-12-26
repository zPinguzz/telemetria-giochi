import tkinter as tk
from pathlib import Path
from tkinter import filedialog, ttk

from Chart import TelemetryChart


def choose_output_directory():
    root = tk.Tk()
    root.withdraw()
    try:
        directory = filedialog.askdirectory(parent=root, title="Save telemetry in folder", mustexist=True)
    finally:
        root.destroy()
    return Path(directory) if directory else None


class Analyser: ## This class is responsible for creating the GUI for the telemetry analyser. It contains a sidebar with controls for selecting the telemetry parameter to display and checkboxes for selecting which laps to display on the chart. The main area of the window displays the TelemetryChart, which visualizes the selected telemetry data.
    def __init__(self, root, session): ## constructor method that initializes the Analyser class. It takes a root Tkinter window and a Session object as parameters.
        sidebar = ttk.Frame(root, padding=12)
        
        sidebar.pack(side="left", fill="y")
        
        self.chart = TelemetryChart(root, session)
        
        self.chart.pack(side="right", expand=True, fill="both")
        ttk.Label(sidebar, text="Parameter").pack(anchor="w")
        
        self.parameter = ttk.Combobox(sidebar, values=session.parameters, state="readonly", width=16)
        
        self.parameter.current(0)
        
        self.parameter.pack(fill="x", pady=(2, 12))
        
        self.parameter.bind("<<ComboboxSelected>>", lambda event: self.update())
        
        ttk.Button(sidebar, text="Select All", command=lambda: self.select_all(True)).pack(fill="x")
        
        ttk.Button(sidebar, text="Deselect All", command=lambda: self.select_all(False)).pack(fill="x")
        
        ttk.Label(sidebar, text="Laps").pack(anchor="w", pady=(12, 4))
        
        panel = ttk.Frame(sidebar)
        
        panel.pack(fill="both", expand=True)
        
        scroll = ttk.Scrollbar(panel)
        
        scroll.pack(side="right", fill="y")
        
        canvas = tk.Canvas(panel, width=114, highlightthickness=0, yscrollcommand=scroll.set)
        
        canvas.pack(fill="both", expand=True)
        
        scroll.configure(command=canvas.yview)
        
        checks = ttk.Frame(canvas)
        
        canvas.create_window(0, 0, window=checks, anchor="nw")
        
        checks.bind("<Configure>", lambda event: canvas.configure(scrollregion=canvas.bbox("all")))
        
        self.selected = {} ## this dictionary will hold the BooleanVar for each lap, allowing us to track which laps are selected for display on the chart.
        
        
        for lap in sorted(session.laps):
            selected = tk.BooleanVar(root, True)
            self.selected[lap] = selected
            tk.Checkbutton(checks, text=f"Lap {lap}", fg=self.chart.colors[lap],
                           variable=selected, command=self.update).pack(anchor="w")

    def update(self):
        self.chart.parameter = self.parameter.get()
        self.chart.visible = {lap for lap, checked in self.selected.items() if checked.get()}
        self.chart.redraw()

    def select_all(self, checked):
        for selected in self.selected.values():
            selected.set(checked)
        self.update()
