import pandas as pd
import matplotlib

# Use non-window backend so Tkinter is not needed
matplotlib.use("Agg")

import matplotlib.pyplot as plt
from io import StringIO

FILE = r"C:\Users\bahar\OneDrive\Desktop\esp32\3\servo_vibration_data.csv"
OUTPUT_FOLDER = r"C:\Users\bahar\OneDrive\Desktop\esp32\3"

with open(FILE, "r", encoding="utf-8", errors="ignore") as f:
    lines = f.readlines()

# Find the real CSV header
header_index = None
for i, line in enumerate(lines):
    if line.startswith("time_ms,mode,angle"):
        header_index = i
        break

if header_index is None:
    raise ValueError("Could not find CSV header line starting with time_ms,mode,angle")

clean_csv = "".join(lines[header_index:])
df = pd.read_csv(StringIO(clean_csv), on_bad_lines="skip")

numeric_cols = ["time_ms", "angle", "vib_mag", "rms_vibration", "peak_vibration"]

for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df = df.dropna(subset=numeric_cols)

print("\nFirst rows:")
print(df.head())

print("\nMode counts:")
print(df["mode"].value_counts())

print("\nState counts:")
print(df["state"].value_counts())

print("\nRMS vibration by mode:")
print(df.groupby("mode")["rms_vibration"].describe())

# Plot 1: RMS over time
plt.figure(figsize=(12, 5))
plt.plot(df["time_ms"], df["rms_vibration"])
plt.xlabel("Time (ms)")
plt.ylabel("RMS Vibration (g)")
plt.title("RMS Vibration Over Time")
plt.grid(True)
plt.tight_layout()
plt.savefig(OUTPUT_FOLDER + r"\rms_over_time.png", dpi=300)
plt.close()

# Plot 2: RMS by mode
plt.figure(figsize=(8, 5))
df.boxplot(column="rms_vibration", by="mode")
plt.xlabel("Operating Mode")
plt.ylabel("RMS Vibration (g)")
plt.title("RMS Vibration by Mode")
plt.suptitle("")
plt.grid(True)
plt.tight_layout()
plt.savefig(OUTPUT_FOLDER + r"\rms_by_mode.png", dpi=300)
plt.close()

# Plot 3: Instant vibration by mode
plt.figure(figsize=(8, 5))
df.boxplot(column="vib_mag", by="mode")
plt.xlabel("Operating Mode")
plt.ylabel("Instant Vibration Magnitude (g)")
plt.title("Instant Vibration Magnitude by Mode")
plt.suptitle("")
plt.grid(True)
plt.tight_layout()
plt.savefig(OUTPUT_FOLDER + r"\vib_mag_by_mode.png", dpi=300)
plt.close()

print("\nPlots saved:")
print(OUTPUT_FOLDER + r"\rms_over_time.png")
print(OUTPUT_FOLDER + r"\rms_by_mode.png")
print(OUTPUT_FOLDER + r"\vib_mag_by_mode.png")