"""Synthetic IQ generator and optional RTL-SDR capture backend."""
import numpy as np

def generate_synthetic_iq(n_samples=262144, sample_rate=1024000,
                          tone_hz=1000.0, snr_db=25.0,
                          deviation_hz=25000.0, seed=7):
    """Generate complex FM IQ with sinusoidal modulation and AWGN."""
    if n_samples < 256:
        raise ValueError("n_samples must be at least 256")
    if not 0 < tone_hz < sample_rate/2:
        raise ValueError("tone_hz must be between 0 and Nyquist")
    rng = np.random.default_rng(seed)
    t = np.arange(n_samples, dtype=np.float64)/sample_rate
    message = np.sin(2*np.pi*tone_hz*t)
    phase = 2*np.pi*deviation_hz*np.cumsum(message)/sample_rate
    signal = np.exp(1j*phase).astype(np.complex64)
    noise_power = np.mean(np.abs(signal)**2)/(10**(snr_db/10))
    noise = np.sqrt(noise_power/2)*(rng.standard_normal(n_samples)+1j*rng.standard_normal(n_samples))
    return (signal+noise).astype(np.complex64)

def capture_rtlsdr(center_freq, sample_rate=1024000,
                   num_samples=262144, gain=None):
    """Capture complex IQ using a compatible RTL-SDR dongle."""
    try:
        from rtlsdr import RtlSdr
    except ImportError as exc:
        raise ImportError("Install pyrtlsdr and the RTL-SDR USB driver for hardware mode.") from exc
    sdr = RtlSdr()
    try:
        sdr.sample_rate = float(sample_rate)
        sdr.center_freq = float(center_freq)
        sdr.gain = "auto" if gain is None else float(gain)
        return np.asarray(sdr.read_samples(int(num_samples)), dtype=np.complex64)
    finally:
        sdr.close()
