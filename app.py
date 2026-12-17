import numpy as np
import matplotlib.pyplot as plt
import streamlit as st
import pandas as pd
import base64
from pathlib import Path

import power_factor

st.set_page_config(
    page_title="Electrical Power Quality Analysis",
    page_icon="⚡",
    layout="wide"
)

st.title("⚡ Electrical Power Quality Analysis System")

st.subheader("Single-Phase Electrical System")

st.write(
    "This system analyzes electrical parameters "
    "and detects power quality disturbances."
)


st.header("⚡ Electrical Parameters")

col1, col2, col3, col4 = st.columns(4)

with col1:
    st.metric("⚡ RMS Voltage", "230 V")

with col2:
    st.metric("〰️ RMS Current", "5 A")

with col3:
    st.metric("📶 Frequency", "50 Hz")

with col4:
    st.metric("◉ Power Factor", "0.8")


st.header("Power Quality Disturbance Detection")

st.subheader("Detection Results")

col1, col2 = st.columns(2)

with col1:
    st.success("Voltage Sag: Detected")
    st.success("Voltage Swell: Detected")
    st.success("Voltage Interruption: Detected")

with col2:
    st.warning("Harmonic Distortion: Detected")
    st.warning("Frequency Variation: Detected")
    st.header("Voltage Waveform")


# Generate time values
t = np.linspace(0, 0.04, 1000)

# Generate 50 Hz voltage waveform
voltage = 230 * np.sqrt(2) * np.sin(2 * np.pi * 50 * t)

# Create graph
fig, ax = plt.subplots(figsize=(10, 2.5))

ax.plot(t, voltage)
ax.set_xlabel("Time (seconds)")
ax.set_ylabel("Voltage (V)")
ax.set_title("Single Phase Voltage Waveform")
ax.grid(True)

# Display graph
st.pyplot(fig)
st.header("Current Waveform")

# Generate current waveform
current = 5 * np.sqrt(2) * np.sin(2 * np.pi * 50 * t)

# Create graph
fig2, ax2 = plt.subplots(figsize=(10, 2.5))

ax2.plot(t, current)

ax2.set_xlabel("Time (seconds)")
ax2.set_ylabel("Current (A)")
ax2.set_title("Single Phase Current Waveform")
ax2.grid(True)

# Display graph
st.pyplot(fig2)
st.header("FFT Frequency Spectrum")

# Generate a signal with fundamental and 3rd harmonic
signal = (
    230 * np.sqrt(2) * np.sin(2 * np.pi * 50 * t)
    + 46 * np.sqrt(2) * np.sin(2 * np.pi * 150 * t)
)

# Perform FFT
N = len(signal)
fft_values = np.fft.fft(signal)
frequencies = np.fft.fftfreq(N, d=t[1] - t[0])

# Get positive frequencies
positive = frequencies >= 0

fig3, ax3 = plt.subplots(figsize=(10, 2.5))
ax3.plot(frequencies[positive], np.abs(fft_values[positive]) * 2 / N)

ax3.set_xlim(0, 300)
ax3.set_xlabel("Frequency (Hz)")
ax3.set_ylabel("Amplitude")
ax3.set_title("FFT Frequency Spectrum")
ax3.grid(True)

st.pyplot(fig3)
st.header("Total Harmonic Distortion (THD)")

# Calculate FFT amplitude
amplitudes = np.abs(fft_values) * 2 / N

# Fundamental frequency: 50 Hz
fundamental = amplitudes[np.argmin(np.abs(frequencies - 50))]

# Harmonics: 100 Hz to 300 Hz
harmonic_indices = [
    np.argmin(np.abs(frequencies - f))
    for f in [100, 150, 200, 250, 300]
]

harmonic_values = amplitudes[harmonic_indices]

# Calculate THD
thd = (np.sqrt(np.sum(harmonic_values ** 2)) / fundamental) * 100

st.metric("Total Harmonic Distortion", f"{thd:.2f}%")

st.header("⚡ Electrical Signal Simulation")
disturbance = st.selectbox(
    "Select Electrical Disturbance",
    [
        "Normal",
        "Voltage Sag",
        "Voltage Swell",
        "Voltage Interruption",
        "Harmonic Distortion",
        "Frequency Variation"
    ]
)

st.write("Generate a single-phase AC voltage signal.")

frequency_input = st.slider(
    "Select Frequency (Hz)",
    min_value=45,
    max_value=55,
    value=50
)

voltage_input = st.slider(
    "Select Voltage (V RMS)",
    min_value=100,
    max_value=250,
    value=230
)

st.write("Selected Frequency:", frequency_input, "Hz")
st.write("Selected Voltage:", voltage_input, "V RMS")

sim_time = np.linspace(0, 0.1, 1000, endpoint=False)

sim_voltage = (
    voltage_input * np.sqrt(2)
    * np.sin(2 * np.pi * frequency_input * sim_time)
)

if disturbance == "Voltage Sag":
    sim_voltage = sim_voltage * 0.6

elif disturbance == "Voltage Swell":
    sim_voltage = sim_voltage * 1.4

elif disturbance == "Voltage Interruption":
    sim_voltage = sim_voltage * 0

elif disturbance == "Harmonic Distortion":
    sim_voltage = (
        voltage_input * np.sqrt(2)
        * (
            np.sin(2 * np.pi * frequency_input * sim_time)
            + 0.2 * np.sin(2 * np.pi * 3 * frequency_input * sim_time)
        )
    )

elif disturbance == "Frequency Variation":
    sim_voltage = (
        voltage_input * np.sqrt(2)
        * np.sin(2 * np.pi * 55 * sim_time)
    )

st.subheader("Simulated Voltage Waveform")

fig_sim, ax_sim = plt.subplots(figsize=(10, 2.5))

ax_sim.plot(sim_time, sim_voltage)

ax_sim.set_xlabel("Time (seconds)")
ax_sim.set_ylabel("Voltage (V)")
ax_sim.set_title("Simulated Single-Phase AC Voltage")
ax_sim.grid(True)

st.pyplot(fig_sim)

simulated_rms = np.sqrt(np.mean(sim_voltage ** 2))

st.metric("Simulated RMS Voltage", f"{simulated_rms:.2f} V")
st.subheader("Disturbance Analysis")
if disturbance == "Frequency Variation":
    simulated_frequency = 55
else:
    simulated_frequency = frequency_input

st.metric(
    "Simulated Frequency",
    f"{simulated_frequency:.2f} Hz"
)
simulated_current = st.slider(
    "Select Current (A)",
    min_value=1,
    max_value=20,
    value=5
)

simulated_apparent_power = simulated_rms * simulated_current

simulated_pf = 0.8
simulated_pf = st.slider(
    "Select Power Factor",
    min_value=0.1,
    max_value=1.0,
    value=0.8,
    step=0.1
)

simulated_active_power = (
    simulated_apparent_power * simulated_pf
)

simulated_reactive_power = (
    simulated_apparent_power * np.sqrt(1 - simulated_pf**2)
)

st.subheader("Simulated Power Analysis")

col1, col2, col3 = st.columns(3)

col1.metric("Apparent Power", f"{simulated_apparent_power:.2f} VA")
col2.metric("Active Power", f"{simulated_active_power:.2f} W")
col3.metric("Reactive Power", f"{simulated_reactive_power:.2f} VAR")
# Simulated Current Waveform

phase_angle = np.arccos(simulated_pf)

sim_current = (
    simulated_current * np.sqrt(2)
    * np.sin(
        2 * np.pi * simulated_frequency * sim_time
        - phase_angle
    )
)

fig_current, ax_current = plt.subplots(figsize=(10, 2.5))

ax_current.plot(sim_time, sim_current)

ax_current.set_xlabel("Time (seconds)")
ax_current.set_ylabel("Current (A)")
ax_current.set_title("Simulated Current Waveform")
ax_current.grid(True)

st.pyplot(fig_current)
st.subheader("Current Harmonic Analysis")

current_fft = np.fft.rfft(sim_current)
current_freq = np.fft.rfftfreq(
    len(sim_current),
    d=sim_time[1] - sim_time[0]
)

current_amplitude = 2 * np.abs(current_fft) / len(sim_current)

fig_current_fft, ax_current_fft = plt.subplots(figsize=(10, 2.5))
ax_current_fft.plot(current_freq, current_amplitude)
ax_current_fft.set_xlim(0, 300)
ax_current_fft.set_xlabel("Frequency (Hz)")
ax_current_fft.set_ylabel("Amplitude (A)")
ax_current_fft.set_title("Current Frequency Spectrum")
ax_current_fft.grid(True)

st.pyplot(fig_current_fft)
col1, col2 = st.columns(2)

col1.metric(
    "Simulated RMS Current",
    f"{simulated_current:.2f} A"
)

col2.metric(
    "Power Factor",
    f"{simulated_pf:.2f}"
)
# Current THD Analysis

simulated_current_thd = 0.0

if disturbance == "Harmonic Distortion":
    simulated_current_thd = 20.0

st.metric(
    "Simulated Current THD",
    f"{simulated_current_thd:.2f}%"
)
# Simulated THD Analysis

if disturbance == "Harmonic Distortion":
    simulated_thd = 20.0
else:
    simulated_thd = 0.0

st.subheader("Simulated Harmonic Analysis")

st.metric(
    "Simulated Voltage THD",
    f"{simulated_thd:.2f}%"
)
# Simulated FFT Analysis

fft_values = np.fft.rfft(sim_voltage)
fft_frequencies = np.fft.rfftfreq(
    len(sim_voltage),
    d=sim_time[1] - sim_time[0]
)

fft_amplitude = (
    2 * np.abs(fft_values) / len(sim_voltage)
)

st.subheader("Simulated FFT Frequency Spectrum")

fig_fft, ax_fft = plt.subplots(figsize=(10, 2.5))

ax_fft.plot(fft_frequencies, fft_amplitude)

ax_fft.set_xlabel("Frequency (Hz)")
ax_fft.set_ylabel("Amplitude (V)")
ax_fft.set_title("Simulated Frequency Spectrum")
ax_fft.set_xlim(0, 300)
ax_fft.grid(True)

st.pyplot(fig_fft)
st.subheader("Power Quality Status")

if disturbance == "Normal":
    st.success("Power Quality: GOOD")
else:
    st.warning(f"Power Quality: DISTURBANCE DETECTED - {disturbance}")
st.subheader("Simulation Summary")

summary = pd.DataFrame({
    "Parameter": [
        "Selected Disturbance",
        "Voltage (V RMS)",
        "Frequency (Hz)",
        "Actual RMS Voltage (V)",
        "Voltage THD (%)"
    ],
    "Value": [
        disturbance,
        voltage_input,
        simulated_frequency,
        round(simulated_rms, 2),
        simulated_thd
    ]
})

st.dataframe(summary, use_container_width=True)
simulation_report = summary.to_csv(index=False)

st.download_button(
    label="Download Simulation Report",
    data=simulation_report,
    file_name="simulation_report.csv",
    mime="text/csv"
)

st.write("Selected Disturbance:", disturbance)

if disturbance == "Normal":
    st.success("Normal Voltage Condition")

else:
    st.warning(f"Detected Condition: {disturbance}")

st.header("Upload Electrical Data")

uploaded_file = st.file_uploader(
    "Upload your CSV file",
    type=["csv"]
)

# Sample CSV download
st.header("Download Sample Electrical Data")

sample_time = np.linspace(0, 0.2, 1000, endpoint=False)

sample_voltage = 325.27 * np.sin(2 * np.pi * 50 * sample_time)

sample_current = 7.071 * np.sin(
    2 * np.pi * 50 * sample_time - 0.3
)

sample_data = pd.DataFrame({
    "Time": sample_time,
    "Voltage": sample_voltage,
    "Current": sample_current
})

csv_file = sample_data.to_csv(index=False)

st.download_button(
    label="Download Sample CSV",
    data=csv_file,
    file_name="sample_electrical_data.csv",
    mime="text/csv"
)


# CSV ANALYSIS
if uploaded_file is not None:

    data = pd.read_csv(uploaded_file)

    required_columns = {"Time", "Voltage", "Current"}

    if not required_columns.issubset(data.columns):
        st.error("CSV must contain Time, Voltage and Current columns.")

    elif len(data) < 2:
        st.error("CSV must contain at least two data rows.")

    else:
        st.success("CSV file uploaded successfully!")

        st.subheader("Uploaded Electrical Data")
        st.dataframe(data)

        voltage_values = data["Voltage"].to_numpy(dtype=float)
        current_values = data["Current"].to_numpy(dtype=float)
        time_values = data["Time"].to_numpy(dtype=float)

        if not (
            np.all(np.isfinite(voltage_values))
            and np.all(np.isfinite(current_values))
            and np.all(np.isfinite(time_values))
        ):
            st.error("CSV contains invalid or missing numerical values.")

        else:
            time_differences = np.diff(time_values)

            if np.any(time_differences <= 0):
                st.error("Time values must be increasing.")

            else:
                time_step = np.mean(time_differences)

                st.write("Total Samples:", len(data))
                st.write("Time Interval:", f"{time_step:.6f} seconds")

                # CSV WAVEFORMS
                st.subheader("CSV Voltage Waveform")

                fig4, ax4 = plt.subplots(figsize=(10, 2.5))
                ax4.plot(time_values, voltage_values)
                ax4.set_xlabel("Time (seconds)")
                ax4.set_ylabel("Voltage (V)")
                ax4.set_title("CSV Voltage Waveform")
                ax4.grid(True)
                st.pyplot(fig4)

                st.subheader("CSV Current Waveform")

                fig5, ax5 = plt.subplots(figsize=(10, 2.5))
                ax5.plot(time_values, current_values)
                ax5.set_xlabel("Time (seconds)")
                ax5.set_ylabel("Current (A)")
                ax5.set_title("CSV Current Waveform")
                ax5.grid(True)
                st.pyplot(fig5)

                # RMS CALCULATIONS
                voltage_rms = np.sqrt(np.mean(voltage_values ** 2))
                current_rms = np.sqrt(np.mean(current_values ** 2))

                st.header("CSV Electrical Parameters")

                col1, col2 = st.columns(2)
                col1.metric("CSV RMS Voltage", f"{voltage_rms:.2f} V")
                col2.metric("CSV RMS Current", f"{current_rms:.2f} A")

                # FREQUENCY ANALYSIS
                N = len(voltage_values)

                fft_result = np.fft.rfft(voltage_values)
                frequencies = np.fft.rfftfreq(N, d=time_step)
                amplitudes = 2 * np.abs(fft_result) / N

                if len(amplitudes) > 0:
                    amplitudes[0] = 0

                peak_index = np.argmax(amplitudes)
                frequency = frequencies[peak_index]

                st.header("CSV Frequency Analysis")
                st.metric("Estimated Frequency", f"{frequency:.2f} Hz")

                # FREQUENCY SPECTRUM
                st.subheader("CSV Frequency Spectrum")

                fig_fft, ax_fft = plt.subplots(figsize=(10, 2.5))
                ax_fft.plot(frequencies, amplitudes)
                ax_fft.set_xlim(0, 300)
                ax_fft.set_xlabel("Frequency (Hz)")
                ax_fft.set_ylabel("Amplitude")
                ax_fft.set_title("CSV Voltage Frequency Spectrum")
                ax_fft.grid(True)
                st.pyplot(fig_fft)

                # THD CALCULATION
                fundamental_index = np.argmin(
                    np.abs(frequencies - frequency)
                )
                fundamental = amplitudes[fundamental_index]

                harmonic_indices = [
                    np.argmin(np.abs(frequencies - frequency * h))
                    for h in range(2, 7)
                ]

                harmonic_values = amplitudes[harmonic_indices]

                if fundamental > 0:
                    thd_value = (
                        np.sqrt(np.sum(harmonic_values ** 2))
                        / fundamental
                    ) * 100
                else:
                    thd_value = 0.0

                st.header("CSV Harmonic Analysis")
                st.metric("CSV Voltage THD", f"{thd_value:.2f}%")

                # AUTOMATIC DISTURBANCE DETECTION
                st.header("CSV Automatic Disturbance Detection")

                nominal_voltage = 230
                window_size = max(
                    1, int(round(0.02 / time_step))
                )

                window_rms_values = []

                for i in range(
                    0,
                    len(voltage_values) - window_size + 1,
                    window_size
                ):
                    window = voltage_values[i:i + window_size]
                    window_rms = np.sqrt(np.mean(window ** 2))
                    window_rms_values.append(window_rms)

                if not window_rms_values:
                    window_rms_values = [voltage_rms]

                if any(v <= 23 for v in window_rms_values):
                    st.error("Voltage Interruption: Detected")
                elif any(v < 207 for v in window_rms_values):
                    st.warning("Voltage Sag: Detected")
                else:
                    st.success("Voltage Sag / Interruption: Not Detected")

                if any(v > 253 for v in window_rms_values):
                    st.warning("Voltage Swell: Detected")
                else:
                    st.success("Voltage Swell: Not Detected")

                if thd_value > 5:
                    st.warning("Harmonic Distortion: Detected")
                else:
                    st.success("Harmonic Distortion: Not Detected")

                if frequency < 49.5 or frequency > 50.5:
                    st.warning("Frequency Variation: Detected")
                else:
                    st.success("Frequency Variation: Not Detected")

                # POWER ANALYSIS
                active_power = np.mean(
                    voltage_values * current_values
                )

                apparent_power = voltage_rms * current_rms

                if apparent_power > 0:
                    power_factor = active_power / apparent_power
                    reactive_power = np.sqrt(
                        max(0, apparent_power ** 2 - active_power ** 2)
                    )
                else:
                    power_factor = 0
                    reactive_power = 0

                st.header("CSV Power Analysis")

                col1, col2, col3 = st.columns(3)
                col1.metric("Active Power", f"{active_power:.2f} W")
                col2.metric("Apparent Power", f"{apparent_power:.2f} VA")
                col3.metric("Reactive Power", f"{reactive_power:.2f} VAR")

                st.metric("Power Factor", f"{power_factor:.3f}")

                # DOWNLOAD ANALYSIS REPORT
                st.header("Download Analysis Report")

                report = f"""
ELECTRICAL POWER QUALITY ANALYSIS REPORT

Input File: {uploaded_file.name}

ELECTRICAL PARAMETERS
RMS Voltage: {voltage_rms:.2f} V
RMS Current: {current_rms:.2f} A
Frequency: {frequency:.2f} Hz

POWER ANALYSIS
Active Power: {active_power:.2f} W
Apparent Power: {apparent_power:.2f} VA
Reactive Power: {reactive_power:.2f} VAR
Power Factor: {power_factor:.3f}

HARMONIC ANALYSIS
Voltage THD: {thd_value:.2f} %
"""

                st.download_button(
                    label="Download Analysis Report",
                    data=report,
                    file_name="Power_Quality_Report.txt",
                    mime="text/plain"
                )


# PROJECT INFORMATION
st.sidebar.title("Project Information")
st.sidebar.write("Project: Electrical Power Quality Analysis")
st.sidebar.write("Domain: Electrical Power Analysis")
st.sidebar.write("Programming Language: Python")
st.sidebar.write("System: Single-Phase AC")

st.sidebar.write("Analysis Methods:")
st.sidebar.write("1. RMS Calculation")
st.sidebar.write("2. FFT Analysis")
st.sidebar.write("3. THD Calculation")
st.sidebar.write("4. Disturbance Detection")
st.sidebar.write("5. Power Analysis")

st.sidebar.info("Developed as an EEE 2nd Year Project")


st.sidebar.write("Project: Electrical Power Quality Analysis")

st.sidebar.write("Domain: Electrical Power Analysis")

st.sidebar.write("Programming Language: Python")

st.sidebar.write("System: Single-Phase AC")

st.sidebar.write("Analysis Methods:")

st.sidebar.write("1. RMS Calculation")
st.sidebar.write("2. FFT Analysis")
st.sidebar.write("3. THD Calculation")
st.sidebar.write("4. Disturbance Detection")
st.sidebar.write("5. Power Analysis")

st.sidebar.info("Developed as an EEE 2nd Year Project")

st.markdown("""
<style>

/* ROYAL BLUE & GOLD THEME */
.stApp {
    background: linear-gradient(
        135deg,
        #08152f 0%,
        #172554 45%,
        #312e81 75%,
        #4c1d95 100%
    );
    background-attachment: fixed;
    color: #e8efff;
}


/* Main layout */
.block-container {
    padding-top: 3rem;
    padding-bottom: 1rem;
    position: relative;
    z-index: 1;
}

/* Main title */
h1 {
    color: #e8c477 !important;
    font-weight: 800 !important;
    text-shadow: 0 0 15px #d6a64b55;
}

/* Section headings */
h2, h3 {
    color: #8bc9f2 !important;
    font-weight: 700 !important;
}

/* Metric cards */
[data-testid="stMetric"] {
    background: linear-gradient(145deg, #142d50, #0c1b33);
    border: 1px solid #397bb0;
    border-radius: 15px;
    padding: 18px;
    min-height: 115px;
    box-shadow: 0 0 12px #1c65a522;
    transition: all 0.25s ease;
}

/* Hover effect */
[data-testid="stMetric"]:hover {
    border: 2px solid #e2b75f;
    box-shadow: 0 0 20px #d6a64b66;
    transform: translateY(-3px);
}

/* Metric text */
[data-testid="stMetricLabel"] {
    color: #b7d9f2 !important;
}

[data-testid="stMetricValue"] {
    color: #e9c574 !important;
    font-weight: 800 !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #081326, #142747);
    border-right: 1px solid #315b87;
}

/* Sidebar headings */
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3 {
    color: #e5bd70 !important;
}

/* Buttons */
.stButton > button {
    background: linear-gradient(90deg, #174c86, #267bb5);
    color: white;
    border: 1px solid #d6a64b;
    border-radius: 9px;
    font-weight: 700;
}

.stButton > button:hover {
    background: #d6a64b;
    color: #071326;
    box-shadow: 0 0 15px #d6a64b66;
}

/* Input fields */
.stTextInput input,
.stNumberInput input {
    background: #102541;
    color: white;
    border: 1px solid #426e9b;
    border-radius: 8px;
}

/* File uploader */
[data-testid="stFileUploader"] {
    background: #102541;
    border: 1px dashed #d6a64b;
    border-radius: 12px;
    padding: 12px;
}

/* Expanders */
[data-testid="stExpander"] {
    background: #10213b;
    border: 1px solid #315b87;
    border-radius: 10px;
}

/* Tables */
[data-testid="stDataFrame"] {
    border: 1px solid #315b87;
    border-radius: 10px;
}

/* Dividers */
hr {
    border-color: #b18a49;
}

</style>
""", unsafe_allow_html=True)



