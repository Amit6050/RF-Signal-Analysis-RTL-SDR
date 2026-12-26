import numpy as np
from rf_analyzer.sources import generate_synthetic_iq
from rf_analyzer.dsp import spectrum_db, fm_demodulate, rms_dbfs

def test_synthetic_iq_shape_and_type():
    x = generate_synthetic_iq(8192, 256000, 1000, 30)
    assert x.shape == (8192,)
    assert np.iscomplexobj(x)

def test_spectrum_shape_and_finite_values():
    x = generate_synthetic_iq(8192, 256000, 1000, 30)
    f, db = spectrum_db(x, 256000)
    assert f.shape == db.shape
    assert np.isfinite(db).all()

def test_fm_demod_output():
    x = generate_synthetic_iq(8192, 256000, 1000, 30)
    audio, rate = fm_demodulate(x, 256000, 48000)
    assert rate == 48000 and audio.size > 0

def test_rms_level_is_finite():
    x = generate_synthetic_iq(8192, 256000, 1000, 30)
    assert np.isfinite(rms_dbfs(x))
