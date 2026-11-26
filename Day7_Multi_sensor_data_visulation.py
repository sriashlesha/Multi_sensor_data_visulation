
import tkinter as tk
import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg

# =========================================
# 1. WINDOW CONFIGURATION
# =========================================

root = tk.Tk()
root.title("Mobile Robot Monitoring Dashboard")
root.geometry("1400x950")
root.configure(bg="#111827")

# =========================================
# 2. SENSOR CONFIGURATION
# =========================================

np.random.seed(42)

NUM_READINGS = 100

sensor_limits = {
    "Distance": (2, 400),
    "Temperature": (0, 60),
    "Battery": (0, 100),
    "Motor Speed": (0, 3000),
    "Infrared": (0, 1000)
}

sensor_units = {
    "Distance": "cm",
    "Temperature": "°C",
    "Battery": "%",
    "Motor Speed": "RPM",
    "Infrared": "Units"
}

# =========================================
# 3. GENERATE   SENSOR DATA
# =========================================
np.random.seed(42)

NUM_READINGS = 100

df = pd.DataFrame({
    "Reading": range(1, NUM_READINGS + 1),

    "Distance": np.random.normal(
        80, 12, NUM_READINGS
    ),

    "Temperature": np.random.normal(
        30, 3, NUM_READINGS
    ),

    "Battery": np.clip(
        np.linspace(100, 65, NUM_READINGS)
        + np.random.normal(0, 1.2, NUM_READINGS),
        0, 100
    ),

    "Motor Speed": np.random.normal(
        1500, 180, NUM_READINGS
    ),

    "Infrared": np.random.normal(
        500, 70, NUM_READINGS
    )
})

# Keep sensor readings within realistic limits
# before adding intentionally abnormal readings.

for sensor in sensor_limits:

    minimum, maximum = sensor_limits[sensor]

    df[sensor] = df[sensor].clip(
        lower=minimum,
        upper=maximum
    )

# Add abnormal readings for testing alerts

df.loc[14, "Distance"] = 450
df.loc[39, "Temperature"] = 75
df.loc[59, "Battery"] = -5
df.loc[79, "Motor Speed"] = 3400
df.loc[89, "Infrared"] = 1200

# Display total readings

print("SENSOR DATA GENERATED SUCCESSFULLY")

for sensor in sensor_limits:
    print(f"{sensor}: {len(df[sensor])} readings")

print("Total Sensor Readings:", NUM_READINGS * len(sensor_limits))
# =========================================
# 4. DETECT ABNORMAL READINGS
# =========================================

anomalies = {}

for sensor, limits in sensor_limits.items():

    minimum, maximum = limits

    anomalies[sensor] = (
        (df[sensor] < minimum) |
        (df[sensor] > maximum)
    )

# =========================================
# 5. DASHBOARD HEADER
# =========================================

header = tk.Frame(root, bg="#111827")
header.pack(fill="x", pady=12)

tk.Label(
    header,
    text=" MOBILE ROBOT MONITORING SYSTEM",
    font=("Arial", 23, "bold"),
    fg="#38bdf8",
    bg="#111827"
).pack()

tk.Label(
    header,
    text=" MULTI-SENSOR DATA VISUALIZATION",
    font=("Arial", 11, "bold"),
    fg="#22c55e",
    bg="#111827"
).pack(pady=5)

# =========================================
# 6. SENSOR OVERVIEW CARDS
# =========================================

cards_frame = tk.Frame(root, bg="#111827")
cards_frame.pack(fill="x", padx=15, pady=10)

for sensor in sensor_limits:

    latest = df[sensor].iloc[-1]

    card = tk.Frame(
        cards_frame,
        bg="#1b263b",
        highlightbackground="#344258",
        highlightthickness=1
    )

    card.pack(
        side="left",
        expand=True,
        fill="x",
        padx=5
    )

    tk.Label(
        card,
        text=sensor.upper(),
        font=("Arial", 10, "bold"),
        fg="#94a3b8",
        bg="#1b263b"
    ).pack(pady=(10, 3))

    tk.Label(
        card,
        text=f"{latest:.1f} {sensor_units[sensor]}",
        font=("Arial", 17, "bold"),
        fg="#38bdf8",
        bg="#1b263b"
    ).pack(pady=10)

# =========================================
# 7. GRAPH AREA
# =========================================

figure = Figure(
    figsize=(13, 7),
    dpi=100
)

figure.patch.set_facecolor("#111827")

axes = figure.subplots(2, 3)

sensor_axes = {
    "Distance": axes[0, 0],
    "Temperature": axes[0, 1],
    "Battery": axes[0, 2],
    "Motor Speed": axes[1, 0],
    "Infrared": axes[1, 1]
}

# =========================================
# 8. INDIVIDUAL SENSOR GRAPHS
# =========================================

for sensor, ax in sensor_axes.items():

    ax.set_facecolor("#1b263b")

    ax.set_title(
        sensor,
        color="#38bdf8",
        fontsize=12,
        fontweight="bold"
    )

    ax.tick_params(colors="white")
    ax.grid(color="#344258", alpha=0.5)

    values = df[sensor]

    ax.plot(
        df["Reading"],
        values,
        color="#38bdf8",
        linewidth=2,
        label=sensor
    )

    abnormal = anomalies[sensor]

    ax.scatter(
        df.loc[abnormal, "Reading"],
        df.loc[abnormal, sensor],
        color="red",
        s=55,
        label="Abnormal",
        zorder=5
    )

    minimum, maximum = sensor_limits[sensor]

    ax.axhline(
        maximum,
        color="orange",
        linestyle="--",
        alpha=0.8
    )

    ax.set_xlabel("Reading Number", color="white")
    ax.set_ylabel(sensor_units[sensor], color="white")

    for spine in ax.spines.values():
        spine.set_color("#475569")

    ax.legend(
        facecolor="#1b263b",
        labelcolor="white",
        fontsize=8
    )

# =========================================
# 9. SENSOR COMPARISON BAR CHART
# =========================================

comparison_ax = axes[1, 2]

comparison_ax.set_facecolor("#1b263b")

normalized = {}

for sensor, limits in sensor_limits.items():

    minimum, maximum = limits

    average = df[sensor].mean()

    normalized[sensor] = (
        (average - minimum) /
        (maximum - minimum)
    ) * 100

comparison_ax.bar(
    list(normalized.keys()),
    list(normalized.values()),
    color="#38bdf8"
)

comparison_ax.set_title(
    "Sensor Average Comparison",
    color="#38bdf8",
    fontweight="bold"
)

comparison_ax.set_ylabel(
    "Normalized Average (%)",
    color="white"
)

comparison_ax.tick_params(
    colors="white",
    axis="x",
    labelrotation=25
)

comparison_ax.grid(
    axis="y",
    color="#344258",
    alpha=0.5
)

for spine in comparison_ax.spines.values():
    spine.set_color("#475569")

figure.tight_layout(pad=2)

canvas = FigureCanvasTkAgg(
    figure,
    master=root
)

canvas.draw()

canvas.get_tk_widget().pack(
    fill="both",
    expand=True,
    padx=15,
    pady=10
)

# =========================================
# 10. SENSOR STATISTICS REPORT
# =========================================

report_frame = tk.Frame(
    root,
    bg="#1b263b"
)

report_frame.pack(
    fill="x",
    padx=20,
    pady=10
)

tk.Label(
    report_frame,
    text="SENSOR STATISTICS REPORT",
    font=("Arial", 15, "bold"),
    fg="#38bdf8",
    bg="#1b263b"
).pack(pady=8)

statistics = []

for sensor in sensor_limits:

    statistics.append({
        "Sensor": sensor,
        "Minimum": round(df[sensor].min(), 2),
        "Maximum": round(df[sensor].max(), 2),
        "Average": round(df[sensor].mean(), 2),
        "Unit": sensor_units[sensor],
        "Abnormal Count": int(anomalies[sensor].sum())
    })

stats_df = pd.DataFrame(statistics)

table_frame = tk.Frame(
    report_frame,
    bg="#1b263b"
)

table_frame.pack(
    fill="x",
    padx=10,
    pady=5
)

columns = list(stats_df.columns)

for col_index, column in enumerate(columns):

    tk.Label(
        table_frame,
        text=column,
        font=("Arial", 10, "bold"),
        fg="#facc15",
        bg="#1b263b",
        width=16
    ).grid(
        row=0,
        column=col_index,
        padx=2,
        pady=5
    )

for row_index, row in enumerate(
    stats_df.itertuples(index=False),
    start=1
):

    for col_index, value in enumerate(row):

        tk.Label(
            table_frame,
            text=str(value),
            font=("Arial", 10),
            fg="white",
            bg="#1b263b",
            width=16
        ).grid(
            row=row_index,
            column=col_index,
            padx=2,
            pady=4
        )

# =========================================
# 11. ABNORMAL SENSOR REPORT
# =========================================

abnormal_frame = tk.Frame(
    root,
    bg="#1b263b"
)

abnormal_frame.pack(
    fill="x",
    padx=20,
    pady=10
)

tk.Label(
    abnormal_frame,
    text="ABNORMAL SENSOR ALERTS",
    font=("Arial", 14, "bold"),
    fg="#ef4444",
    bg="#1b263b"
).pack(pady=8)

for sensor in sensor_limits:

    for index in df[anomalies[sensor]].index:

        message = (
            f"Reading {index + 1} | "
            f"{sensor}: {df.loc[index, sensor]:.2f} "
            f"{sensor_units[sensor]} | ABNORMAL"
        )

        tk.Label(
            abnormal_frame,
            text=message,
            font=("Arial", 10),
            fg="#fca5a5",
            bg="#1b263b"
        ).pack(anchor="w", padx=20, pady=2)

# =========================================
# 12. SAVE SENSOR DATA
# =========================================

df.to_csv(
    "robot_sensor_readings.csv",
    index=False
)

tk.Label(
    root,
    text="Report Generated Successfully | 100 Sensor Readings",
    font=("Arial", 10, "bold"),
    fg="#22c55e",
    bg="#111827"
).pack(pady=8)

# =========================================
# 13. RUN DESKTOP DASHBOARD
# =========================================

root.mainloop()
