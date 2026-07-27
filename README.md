cat > README.md <<'EOF'
<div align="center">

# ESP32 Predictive Maintenance System

### Real-time vibration monitoring, condition classification, data analysis, and dashboard visualization

An end-to-end predictive-maintenance prototype built with an ESP32, an IMU sensor, Python, FastAPI, and React.

<br>

[▶ Watch the Demo](media/videos/final-setup.mp4) ·
[View Dashboard](#dashboard) ·
[Explore Analysis](#data-analysis) ·
[Run the Project](#running-the-project)

</div>

---

## Demo

<div align="center">

[![Watch the project demonstration](media/images/setup-final.jpg)](media/videos/final-setup.mp4)

**Click the image above to watch the complete hardware demonstration.**

</div>

---

## Project Overview

This project demonstrates how vibration data can be collected and analyzed to identify changes in a machine's operating condition before failure occurs.

An ESP32 collects motion data from an IMU while a servo motor creates different operating conditions. The firmware calculates vibration measurements in real time, displays the current state on an OLED screen, and sends structured data to a software pipeline for storage, analysis, and visualization.

The system classifies measurements into three operating states:

| State | Meaning |
|---|---|
| **NORMAL** | Vibration remains within the expected operating range |
| **ALERT** | Vibration has increased and may require inspection |
| **FAULT** | Vibration exceeds the configured fault threshold |

---

## System Showcase

<table>
<tr>
<td width="50%" align="center">

### Hardware Prototype

<img src="media/images/setup-final.jpg" alt="Complete ESP32 predictive maintenance hardware setup" width="100%">

</td>
<td width="50%" align="center">

### Live Dashboard

<img src="media/images/dashboard.jpg" alt="React predictive maintenance dashboard" width="100%">

</td>
</tr>
</table>

<table>
<tr>
<td width="50%" align="center">

### OLED Monitoring

<img src="media/images/screen.jpg" alt="OLED displaying live vibration measurements" width="100%">

</td>
<td width="50%" align="center">

### Servo Test Mechanism

<img src="media/images/servo-motor.jpg" alt="Servo motor used to generate operating conditions" width="100%">

</td>
</tr>
</table>

---

## How It Works

```text
Servo movement
      ↓
IMU vibration measurements
      ↓
ESP32 sampling and RMS calculation
      ↓
NORMAL / ALERT / FAULT classification
      ↓
Serial data transmission
      ↓
Python and FastAPI backend
      ↓
CSV storage and analysis
      ↓
React dashboard visualization