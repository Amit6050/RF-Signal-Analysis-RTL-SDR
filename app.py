import numpy as np
import streamlit as st
import plotly.graph_objects as go
from rf_analyzer.dsp import spectrum_db, fm_demodulate, estimate_peak_frequency, rms_dbfs
from rf_analyzer.sources import generate_synthetic_iq, capture_rtlsdr

st.set_page_config(page_title="RF Signal Analysis", page_icon="📡", layout="wide")
st.title("📡 RF Signal Analysis Using RTL-SDR")
st.caption("Complex I/Q acquisition • FFT spectrum • constellation • waterfall • FM demodulation")

with st.sidebar:
    st.header("Receiver configuration")
    source = st.radio("Signal source", ["Synthetic IQ (no hardware)", "RTL-SDR receiver"])
    center_mhz = st.number_input("Center frequency (MHz)", 24.0, 1766.0, 100.0, 0.1)
    sample_rate = st.selectbox("Sample rate (S/s)", [250000, 1024000, 1800000, 2048000], index=1)
    gain = st.selectbox("RTL-SDR gain (dB)", ["auto", 0, 10, 20, 30, 40, 49.6])
    n_samples = st.selectbox("Samples per capture", [131072, 262144, 524288], index=1)
    st.divider()
    tone_hz = st.slider("Synthetic modulation tone (Hz)", 300, 5000, 1000, 100)
    snr_db = st.slider("Synthetic SNR (dB)", 0, 50, 25)

if st.button("▶ Capture IQ samples", type="primary", use_container_width=True):
    try:
        if source.startswith("Synthetic"):
            iq = generate_synthetic_iq(n_samples, sample_rate, tone_hz, snr_db)
            label = "Synthetic IQ"
        else:
            iq = capture_rtlsdr(center_mhz * 1e6, sample_rate, n_samples,
                                None if gain == "auto" else float(gain))
            label = "RTL-SDR"
        st.session_state.update(iq=iq, fs=float(sample_rate),
                                fc=float(center_mhz) * 1e6, source_name=label)
    except Exception as exc:
        st.error(f"Capture failed: {exc}")

if "iq" not in st.session_state:
    st.info("Select Synthetic IQ to test the DSP pipeline without hardware, then click Capture IQ samples.")
    st.stop()

iq = np.asarray(st.session_state.iq, dtype=np.complex64)
fs, fc = st.session_state.fs, st.session_state.fc
peak_hz, peak_db = estimate_peak_frequency(iq, fs)
level = rms_dbfs(iq)
freq, mag_db = spectrum_db(iq, fs)

a, b, c, d = st.columns(4)
a.metric("Input", st.session_state.source_name)
b.metric("Center frequency", f"{fc/1e6:.4f} MHz")
c.metric("Strongest offset", f"{peak_hz/1e3:+.2f} kHz")
d.metric("IQ RMS", f"{level:.1f} dBFS")

left, right = st.columns(2)
with left:
    st.subheader("Frequency spectrum")
    fig = go.Figure(go.Scatter(x=freq/1e3, y=mag_db, mode="lines", name="Spectrum"))
    fig.update_layout(template="plotly_dark", height=380,
                      xaxis_title="Frequency offset (kHz)", yaxis_title="Magnitude (dB, normalized)")
    st.plotly_chart(fig, use_container_width=True)
with right:
    st.subheader("I/Q constellation")
    view = iq[::max(1, len(iq)//5000)][:5000]
    fig = go.Figure(go.Scatter(x=view.real, y=view.imag, mode="markers",
                               marker=dict(size=3, opacity=.55)))
    fig.update_layout(template="plotly_dark", height=380, xaxis_title="I", yaxis_title="Q",
                      yaxis=dict(scaleanchor="x", scaleratio=1))
    st.plotly_chart(fig, use_container_width=True)

st.subheader("Waterfall / spectrogram")
if st.button("Generate waterfall"):
    nfft, hop = 1024, 512
    rows = []
    window = np.hanning(nfft)
    for start in range(0, len(iq)-nfft, hop):
        spec = np.fft.fftshift(np.fft.fft(iq[start:start+nfft]*window))
        rows.append(20*np.log10(np.abs(spec)/(np.max(np.abs(spec))+1e-12)+1e-12))
    if rows:
        wf = go.Figure(go.Heatmap(z=np.asarray(rows),
            x=np.fft.fftshift(np.fft.fftfreq(nfft, 1/fs))/1e3,
            y=np.arange(len(rows))*hop/fs, colorscale="Viridis"))
        wf.update_layout(template="plotly_dark", height=420,
                         xaxis_title="Frequency offset (kHz)", yaxis_title="Time (s)")
        st.plotly_chart(wf, use_container_width=True)
    else:
        st.warning("Not enough samples for the waterfall.")

st.subheader("Basic FM demodulation")
if st.button("Demodulate captured IQ"):
    try:
        audio, rate = fm_demodulate(iq, fs)
        audio = np.clip(audio/(np.max(np.abs(audio))+1e-12)*0.9, -1, 1)
        st.audio(audio.astype(np.float32).tobytes(), sample_rate=rate)
    except Exception as exc:
        st.error(f"Demodulation failed: {exc}")

with st.expander("Engineering notes and limitations"):
    st.markdown("""
    - IQ samples represent complex baseband: x[n] = I[n] + jQ[n].
    - FFT spectrum is relative to the selected center frequency.
    - FM discriminator: y[n] = angle(x[n] * conjugate(x[n-1])).
    - Synthetic mode is generated test data, not live radio reception.
    - FM broadcast reception needs channel filtering, suitable sample rates,
      de-emphasis and additional processing for production-quality audio.
    - Only receive signals you are legally permitted to monitor.
    """)
