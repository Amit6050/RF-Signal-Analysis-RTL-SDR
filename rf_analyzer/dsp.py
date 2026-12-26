"""Digital signal processing helpers for complex IQ samples."""
from fractions import Fraction
import numpy as np
from scipy.signal import resample_poly

def spectrum_db(iq, sample_rate, nfft=None):
    """Return FFT frequency offsets (Hz) and normalized magnitude (dB)."""
    x = np.asarray(iq, dtype=np.complex64)
    if x.size == 0:
        raise ValueError("IQ buffer is empty")
    nfft = int(nfft or min(65536, 2 ** int(np.floor(np.log2(x.size)))))
    nfft = max(256, min(nfft, x.size))
    window = np.hanning(nfft)
    spectrum = np.fft.fftshift(np.fft.fft(x[:nfft] * window))
    magnitude = np.abs(spectrum)
    db = 20*np.log10(magnitude/(magnitude.max()+1e-12)+1e-12)
    freq = np.fft.fftshift(np.fft.fftfreq(nfft, d=1.0/sample_rate))
    return freq, db

def estimate_peak_frequency(iq, sample_rate):
    """Return strongest non-DC frequency offset (Hz) and normalized dB."""
    freq, db = spectrum_db(iq, sample_rate)
    db = db.copy()
    db[np.abs(freq) < sample_rate/len(freq)] = -120.0
    idx = int(np.argmax(db))
    return float(freq[idx]), float(db[idx])

def rms_dbfs(iq):
    """Complex-sample RMS level; magnitude 1 is defined as 0 dBFS."""
    x = np.asarray(iq, dtype=np.complex64)
    if not x.size:
        return float("-inf")
    return float(20*np.log10(np.sqrt(np.mean(np.abs(x)**2))+1e-12))

def fm_demodulate(iq, sample_rate, audio_rate=48000):
    """Basic quadrature FM discriminator and polyphase audio resampling."""
    x = np.asarray(iq, dtype=np.complex64)
    if x.size < 4:
        raise ValueError("At least four IQ samples are required")
    audio = np.angle(x[1:] * np.conj(x[:-1])).astype(np.float32)
    ratio = Fraction(int(audio_rate), int(sample_rate)).limit_denominator(1000)
    audio = resample_poly(audio, ratio.numerator, ratio.denominator).astype(np.float32)
    audio -= np.mean(audio)
    return audio, int(audio_rate)
