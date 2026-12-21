"""Scene facts that the data and every method rely on. No solver call."""
import numpy as np

from experiments.fit_space_time_shapes import scene as S


def test_bodies_are_exact_fourier_curves():
    phi = 2*np.pi*np.arange(64)/64
    for t in (0.0, 0.3, 1.0):
        r1 = 0.75+0.35*t+(0.10+0.20*t)*np.cos(2*phi-0.4)+0.12*np.sin(np.pi*t)*np.cos(3*phi+1.0)
        z1 = complex(-0.3+0.15*t, -0.1+0.25*t)+r1*np.exp(1j*phi)
        np.testing.assert_allclose(S.body_1(t).values(64), z1, atol=1e-14)
        r2 = (1.0+0.22*np.cos(2*phi)+0.15*np.cos(4*np.pi*t)*np.cos(3*phi+0.5)
              + 0.10*np.sin(4*np.pi*t)*np.cos(2*phi+1.2)+0.08*t*np.cos(4*phi))
        np.testing.assert_allclose(S.body_2(t).values(64), r2*np.exp(1j*phi), atol=1e-14)
    assert S.body_1(0.5).band == 4 and S.body_2(0.5).band == 5


def test_frequencies_match_the_instructions():
    np.testing.assert_allclose([S.frequency_hz(k)/1e6 for k in S.WAVENUMBERS], [97.4, 194.8, 292.2], atol=0.05)
    assert S.CONTRAST == 1/6


def test_setting_b_scans_back_and_forth_one_trace_per_frame():
    setting = S.setting_b()
    x = np.array([frame.sources[0, 0] for frame in setting.frames])
    assert len(setting.frames) == 48 and all(frame.traces == 1 for frame in setting.frames)
    np.testing.assert_allclose(x[:12], np.linspace(-5.5, 5.5, 12))
    np.testing.assert_allclose(x[12:24], x[:12][::-1])
    np.testing.assert_allclose(x[24:], x[:24])
    np.testing.assert_allclose([frame.time for frame in setting.frames], (np.arange(48)+0.5)/48)
    assert [S.pass_of(frame) for frame in setting.frames] == [f//12 for f in range(48)]
    for frame in setting.frames:
        np.testing.assert_allclose(frame.receivers-frame.sources, [[0.3, 0.0]])
        np.testing.assert_allclose(frame.sources[:, 1], 3.2)


def test_frame_counts_and_traces_of_the_other_settings():
    a, c, d = S.setting_a(), S.setting_c(1), S.setting_d()
    assert (len(a.frames), a.frames[0].traces, a.frames[0].acquisition().data_shape) == (24, 64, (8, 8))
    assert (len(c.frames), c.frames[0].traces) == (40, 3)
    assert (len(d.frames), d.frames[0].traces) == (24, 1)
    assert a.start_radius == d.start_radius == 0.9 and c.start_radius == 1.0


def test_given_pose_moves_the_antennas_into_the_body_frame():
    setting = S.setting_c(1)
    frame = setting.frames[7]
    own = frame.acquisition().sources
    back = frame.offset+np.exp(1j*frame.angle)*(own[:, 0]+1j*own[:, 1])
    np.testing.assert_allclose(back, frame.sources[:, 0]+1j*frame.sources[:, 1], atol=1e-13)
    still = S.setting_c(0).frames[7]
    np.testing.assert_allclose(still.acquisition().sources, still.sources-[still.offset.real, 0.0], atol=1e-13)


def test_noise_level_is_a_fraction_of_the_rms_field_per_frequency():
    setting = S.setting_b()
    rng = np.random.default_rng(1)
    clean = (rng.standard_normal((48, 3, 1))+1j*rng.standard_normal((48, 3, 1)))*np.array([1.0, 2.0, 5.0])[None, :, None]
    data, sigma = S.noisy(clean, setting, 0.05, 0)
    np.testing.assert_allclose(sigma, 0.05*np.sqrt(np.mean(np.abs(clean)**2, axis=(0, 2))))
    again, _ = S.noisy(clean, setting, 0.05, 0)
    other, _ = S.noisy(clean, setting, 0.05, 1)
    assert np.array_equal(data, again) and not np.array_equal(data, other)
    unit = S.noise_draw((200000,), setting, 0.05, 0)
    assert abs(np.mean(np.abs(unit)**2)-1) < 0.01 and abs(np.mean(unit.real**2)-0.5) < 0.01
