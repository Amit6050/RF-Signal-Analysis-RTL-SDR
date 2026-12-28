# RF Signal Analysis Using RTL-SDR and Python

A software-defined radio learning project for complex I/Q capture, FFT spectrum analysis, constellation visualization, waterfall plots and basic FM demodulation.

> **Status:** Reconstructed software implementation. Synthetic-IQ mode is testable without hardware. RTL-SDR mode requires a compatible dongle and driver. Do not claim live RF measurements unless you have run the receiver with hardware.

## Features
- Synthetic complex-IQ FM test signal with adjustable SNR and modulation tone
- Optional live IQ capture through RTL-SDR using pyrtlsdr
- FFT spectrum analyzer with frequency-offset axis
- I/Q constellation display
- Waterfall / spectrogram from captured samples
- Basic quadrature FM discriminator and audio playback
- DSP helper functions and unit tests

## Architecture
```text
Signal source
  ├── Synthetic IQ generator
  └── RTL-SDR receiver
          |
          v
    Complex I/Q buffer
       /    |      \
      v     v       v
     FFT  I/Q plot  FM discriminator
      |                |
   Spectrum          Audio
      |
   Waterfall
```

## Requirements
- Python 3.10+
- Windows, Linux or macOS
- Synthetic mode: no SDR hardware required
- RTL-SDR mode: compatible RTL2832U dongle, USB driver and pyrtlsdr

## Install and run (Windows PowerShell)
```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```

## Install and run (Linux / macOS)
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
pip install -r requirements.txt
streamlit run app.py
```
Open the local URL printed by Streamlit, usually http://localhost:8501.

## Synthetic mode
1. Select **Synthetic IQ (no hardware)**.
2. Set center frequency, sample rate, modulation tone and SNR.
3. Click **Capture IQ samples**.
4. Inspect spectrum and constellation.
5. Generate a waterfall and try FM demodulation.

Synthetic data validates the DSP pipeline; it is not a radio transmission or hardware measurement.

## RTL-SDR mode
1. Connect the dongle and install its correct USB driver.
2. Install pyrtlsdr and any required native RTL-SDR library.
3. Select **RTL-SDR receiver**, choose a permitted center frequency and sample rate.
4. Choose automatic or manual gain and capture samples.

Hardware setup varies by operating system and device. Close other SDR applications if the device is already in use.

## DSP principles
Complex baseband samples:
`x[n] = I[n] + jQ[n]`

RF frequency:
`f_RF = f_center + f_offset`

Quadrature FM discriminator:
`y[n] = angle(x[n] * conjugate(x[n-1]))`

This is a basic educational discriminator. Practical broadcast-FM reception also needs channel filtering, resampling, de-emphasis and additional processing.

## Tests
```bash
pytest -q
```

## Limitations and responsible use
- RTL-SDR capture is receive-only.
- Synthetic mode produces simulated samples, not real RF data.
- FM demodulation may not produce intelligible audio for arbitrary captures.
- Frequency accuracy depends on oscillator calibration and sample-rate accuracy.
- Only monitor signals you are legally permitted to receive. Do not intercept private or protected communications.

## Future work
- Add AM and NFM/WFM demodulators
- Add channel filters and decimation
- Add PPM frequency correction
- Add IQ recording and replay
- Export spectrum measurements to CSV
- Add GNU Radio Companion flowgraph and hardware validation results

## Resume description
**RF Signal Analysis Using RTL-SDR and Python** — Developed and tested a Python-based Software Defined Radio (SDR) application featuring synthetic complex I/Q signal generation and analysis, FFT-based spectrum visualization, I/Q constellation plots, waterfall display and basic FM demodulation. Built an interactive Streamlit dashboard with optional RTL-SDR hardware input for live signal acquisition.
