import { useEffect, useState } from "react";
import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";
import "./App.css";

const MAX_POINTS = 160;

function App() {
  const [latest, setLatest] = useState(null);
  const [samples, setSamples] = useState([]);
  const [connectionStatus, setConnectionStatus] = useState("Connecting");

  useEffect(() => {
    const interval = setInterval(async () => {
      try {
        const response = await fetch("http://127.0.0.1:8000/latest");
        const data = await response.json();

        if (!data || data.message) return;

        setLatest(data);
        setConnectionStatus("Connected");

        setSamples((prev) => {
          const last = prev[prev.length - 1];

          if (last && last.time_ms === data.time_ms) {
            return prev;
          }

          const updated = [...prev, data];
          return updated.length > MAX_POINTS
            ? updated.slice(updated.length - MAX_POINTS)
            : updated;
        });
      } catch {
        setConnectionStatus("Disconnected");
      }
    }, 250);

    return () => clearInterval(interval);
  }, []);

  const stateClass =
    latest?.state === "FAULT"
      ? "fault"
      : latest?.state === "MILD_VIB"
      ? "mild"
      : "normal";

  return (
    <main className="page">
      <section className="hero">
        <div>
          <p className="eyebrow">ESP32 Predictive Maintenance</p>
          <h1>Live Vibration DAQ Dashboard</h1>
          <p className="subtitle">
            Real-time vibration telemetry from an ESP32 edge device using a
            GY-6500 IMU, RMS feature extraction, CSV logging, and live state
            classification.
          </p>
        </div>

        <div className={`status-pill ${stateClass}`}>
          {latest?.state || "WAITING"}
        </div>
      </section>

      <section className="cards">
        <div className="card">
          <p>Connection</p>
          <h2>{connectionStatus}</h2>
        </div>

        <div className="card">
          <p>Mode</p>
          <h2>{latest?.mode || "--"}</h2>
        </div>

        <div className="card">
          <p>Servo angle</p>
          <h2>{latest ? `${latest.angle}°` : "--"}</h2>
        </div>

        <div className="card">
          <p>RMS vibration</p>
          <h2>{latest ? `${latest.rms_vibration.toFixed(4)} g` : "--"}</h2>
        </div>

        <div className="card">
          <p>Instant vibration</p>
          <h2>{latest ? `${latest.vib_mag.toFixed(4)} g` : "--"}</h2>
        </div>

        <div className="card">
          <p>Peak vibration</p>
          <h2>{latest ? `${latest.peak_vibration.toFixed(4)} g` : "--"}</h2>
        </div>
      </section>

      <section className="panel">
        <div className="panel-header">
          <div>
            <h2>Live RMS vibration</h2>
            <p>Moving RMS vibration feature streamed from the ESP32.</p>
          </div>
        </div>

        <div className="chart-wrap">
          <ResponsiveContainer width="100%" height={360}>
            <LineChart data={samples}>
              <CartesianGrid strokeDasharray="3 3" />
              <XAxis
                dataKey="time_ms"
                tickFormatter={(value) => `${Math.round(value / 1000)}s`}
              />
              <YAxis domain={["auto", "auto"]} />
              <Tooltip
                formatter={(value) =>
                  typeof value === "number" ? value.toFixed(4) : value
                }
                labelFormatter={(value) => `Time: ${value} ms`}
              />
              <Line
                type="monotone"
                dataKey="rms_vibration"
                name="RMS vibration"
                strokeWidth={2}
                dot={false}
                isAnimationActive={false}
              />
            </LineChart>
          </ResponsiveContainer>
        </div>
      </section>

      <section className="panel">
        <h2>Recent samples</h2>

        <table>
          <thead>
            <tr>
              <th>Time</th>
              <th>Mode</th>
              <th>Angle</th>
              <th>RMS</th>
              <th>Peak</th>
              <th>State</th>
            </tr>
          </thead>

          <tbody>
            {samples.slice(-12).reverse().map((sample, index) => (
              <tr key={`${sample.time_ms}-${index}`}>
                <td>{sample.time_ms}</td>
                <td>{sample.mode}</td>
                <td>{sample.angle}</td>
                <td>{sample.rms_vibration.toFixed(4)}</td>
                <td>{sample.peak_vibration.toFixed(4)}</td>
                <td>{sample.state}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </section>
    </main>
  );
}

export default App;