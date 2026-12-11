import numpy as np
import pytest

from data_generator import generate_multichannel_signal, inject_anomaly, generate_dataset


class TestGenerateMultichannelSignal:
    def test_returns_correct_structure(self):
        signals, freqs = generate_multichannel_signal(
            n_channels=3, n_samples=100, noise_level=0.1,
            freq_range=(1.0, 5.0), seed=42
        )
        assert isinstance(signals, list)
        assert isinstance(freqs, list)
        assert len(signals) == 3
        assert len(freqs) == 3
        for ch in signals:
            assert isinstance(ch, np.ndarray)
        for f in freqs:
            assert isinstance(f, float)

    def test_correct_shapes(self):
        n_channels, n_samples = 4, 200
        signals, freqs = generate_multichannel_signal(
            n_channels=n_channels, n_samples=n_samples, noise_level=0.05,
            freq_range=(0.5, 3.0), seed=1
        )
        assert len(signals) == n_channels
        assert len(freqs) == n_channels
        for ch in signals:
            assert ch.shape == (n_samples,)

    def test_determinism_same_seed(self):
        s1, f1 = generate_multichannel_signal(
            n_channels=2, n_samples=50, noise_level=0.1,
            freq_range=(1.0, 4.0), seed=99
        )
        s2, f2 = generate_multichannel_signal(
            n_channels=2, n_samples=50, noise_level=0.1,
            freq_range=(1.0, 4.0), seed=99
        )
        assert f1 == f2
        for a, b in zip(s1, s2):
            assert np.array_equal(a, b)

    def test_different_seeds_produce_different_signals(self):
        s1, _ = generate_multichannel_signal(
            n_channels=2, n_samples=100, noise_level=0.5,
            freq_range=(1.0, 4.0), seed=10
        )
        s2, _ = generate_multichannel_signal(
            n_channels=2, n_samples=100, noise_level=0.5,
            freq_range=(1.0, 4.0), seed=20
        )
        any_diff = any(not np.array_equal(a, b) for a, b in zip(s1, s2))
        assert any_diff

    def test_freqs_within_range(self):
        lo, hi = 2.0, 8.0
        _, freqs = generate_multichannel_signal(
            n_channels=5, n_samples=64, noise_level=0.01,
            freq_range=(lo, hi), seed=55
        )
        for f in freqs:
            assert lo <= f <= hi

    def test_single_channel_single_sample(self):
        signals, freqs = generate_multichannel_signal(
            n_channels=1, n_samples=1, noise_level=0.0,
            freq_range=(1.0, 2.0), seed=7
        )
        assert len(signals) == 1
        assert signals[0].shape == (1,)

    def test_zero_noise_level(self):
        signals, _ = generate_multichannel_signal(
            n_channels=1, n_samples=50, noise_level=0.0,
            freq_range=(1.0, 3.0), seed=3
        )
        assert np.all(np.isfinite(signals[0]))


class TestInjectAnomaly:
    def _base_signal(self, n_channels=3, n_samples=100, seed=42):
        signals, _ = generate_multichannel_signal(
            n_channels=n_channels, n_samples=n_samples,
            noise_level=0.05, freq_range=(1.0, 4.0), seed=seed
        )
        return signals

    def test_returns_correct_structure(self):
        sig = self._base_signal()
        modified, gt = inject_anomaly(
            sig, "spike", start=10, duration=5, amplitude=1.0, seed=0
        )
        assert isinstance(modified, list)
        assert isinstance(gt, dict)
        assert len(modified) == len(sig)

    def test_ground_truth_keys(self):
        sig = self._base_signal()
        _, gt = inject_anomaly(
            sig, "drop", start=20, duration=8, amplitude=2.0, seed=1
        )
        expected_keys = {"channel", "type", "start", "duration", "amplitude", "end"}
        assert set(gt.keys()) == expected_keys

    def test_ground_truth_values(self):
        sig = self._base_signal()
        _, gt = inject_anomaly(
            sig, "spike", start=15, duration=7, amplitude=3.0, seed=2
        )
        assert gt["type"] == "spike"
        assert gt["start"] == 15
        assert gt["duration"] == 7
        assert gt["end"] == 22
        assert gt["amplitude"] == 3.0
        assert isinstance(gt["channel"], int)
        assert 0 <= gt["channel"] < len(sig)

    def test_does_not_modify_original(self):
        sig = self._base_signal()
        originals = [ch.copy() for ch in sig]
        inject_anomaly(sig, "spike", start=10, duration=5, amplitude=1.0, seed=3)
        for orig, ch in zip(originals, sig):
            assert np.array_equal(orig, ch)

    def test_spike_injects_anomaly(self):
        n_samples = 100
        sig = self._base_signal(n_channels=3, n_samples=n_samples)
        modified, gt = inject_anomaly(
            sig, "spike", start=30, duration=5, amplitude=10.0, seed=4
        )
        ch = gt["channel"]
        start = gt["start"]
        end = gt["end"]
        max_before = np.max(np.abs(modified[ch][:start]))
        max_in_region = np.max(np.abs(modified[ch][start:end]))
        assert max_in_region > max_before

    def test_drop_forces_near_zero(self):
        sig = self._base_signal(n_channels=3, n_samples=100)
        modified, gt = inject_anomaly(
            sig, "drop", start=40, duration=10, amplitude=1.0, seed=5
        )
        ch = gt["channel"]
        start = gt["start"]
        end = gt["end"]
        region = modified[ch][start:end]
        before_mean = np.mean(np.abs(modified[ch][:start]))
        assert np.mean(np.abs(region)) < before_mean

    def test_flatline_constant(self):
        sig = self._base_signal(n_channels=3, n_samples=100)
        modified, gt = inject_anomaly(
            sig, "flatline", start=50, duration=10, amplitude=1.0, seed=6
        )
        ch = gt["channel"]
        start = gt["start"]
        end = gt["end"]
        region = modified[ch][start:end]
        assert np.all(np.abs(region - region[0]) < 1e-10)

    def test_amplitude_shift_changes_values(self):
        sig = self._base_signal(n_channels=3, n_samples=100)
        modified, gt = inject_anomaly(
            sig, "amplitude_shift", start=60, duration=10, amplitude=5.0, seed=7
        )
        ch = gt["channel"]
        start = gt["start"]
        end = gt["end"]
        region = modified[ch][start:end]
        original_region = sig[ch][start:end]
        assert not np.allclose(region, original_region)

    def test_determinism_with_seed(self):
        sig = self._base_signal()
        m1, gt1 = inject_anomaly(sig, "spike", start=10, duration=5, amplitude=1.0, seed=42)
        m2, gt2 = inject_anomaly(sig, "spike", start=10, duration=5, amplitude=1.0, seed=42)
        assert gt1 == gt2
        for a, b in zip(m1, m2):
            assert np.array_equal(a, b)

    def test_different_seeds_may_select_different_channels(self):
        sig = self._base_signal(n_channels=5, n_samples=200)
        channels = set()
        for s in range(20):
            _, gt = inject_anomaly(sig, "spike", start=50, duration=5, amplitude=1.0, seed=s)
            channels.add(gt["channel"])
        assert len(channels) > 1

    @pytest.mark.parametrize("anomaly_type", ["spike", "drop", "flatline", "amplitude_shift"])
    def test_all_anomaly_types_supported(self, anomaly_type):
        sig = self._base_signal()
        modified, gt = inject_anomaly(
            sig, anomaly_type, start=20, duration=5, amplitude=2.0, seed=8
        )
        assert gt["type"] == anomaly_type
        assert len(modified) == len(sig)


class TestGenerateDataset:
    def test_returns_correct_structure(self):
        signals, annotations = generate_dataset(
            n_channels=3, n_samples=200, n_anomalies=2,
            anomaly_types=("spike", "drop"), noise_level=0.1,
            freq_range=(1.0, 5.0), seed=42
        )
        assert isinstance(signals, list)
        assert isinstance(annotations, list)
        assert len(signals) == 3
        assert len(annotations) <= 2
        for ch in signals:
            assert isinstance(ch, np.ndarray)
            assert ch.shape == (200,)
        for ann in annotations:
            assert isinstance(ann, dict)

    def test_annotation_schema(self):
        _, annotations = generate_dataset(
            n_channels=2, n_samples=200, n_anomalies=3,
            anomaly_types=("spike", "drop", "flatline"), noise_level=0.05,
            freq_range=(1.0, 4.0), seed=7
        )
        expected_keys = {"channel", "type", "start", "duration", "amplitude", "end"}
        for ann in annotations:
            assert set(ann.keys()) == expected_keys
            assert isinstance(ann["channel"], int)
            assert ann["channel"] >= 0
            assert isinstance(ann["type"], str)
            assert isinstance(ann["start"], int)
            assert isinstance(ann["duration"], int)
            assert isinstance(ann["amplitude"], float)
            assert isinstance(ann["end"], int)
            assert ann["end"] == ann["start"] + ann["duration"]

    def test_annotations_sorted_by_start(self):
        _, annotations = generate_dataset(
            n_channels=3, n_samples=300, n_anomalies=5,
            anomaly_types=("spike", "drop", "flatline", "amplitude_shift"),
            noise_level=0.1, freq_range=(1.0, 5.0), seed=13
        )
        starts = [a["start"] for a in annotations]
        assert starts == sorted(starts)

    def test_anomalies_do_not_overlap(self):
        _, annotations = generate_dataset(
            n_channels=3, n_samples=300, n_anomalies=5,
            anomaly_types=("spike", "drop", "flatline", "amplitude_shift"),
            noise_level=0.1, freq_range=(1.0, 5.0), seed=21
        )
        for i in range(1, len(annotations)):
            assert annotations[i]["start"] >= annotations[i - 1]["end"]

    def test_determinism_same_seed(self):
        s1, a1 = generate_dataset(
            n_channels=2, n_samples=150, n_anomalies=3,
            anomaly_types=("spike", "drop"), noise_level=0.1,
            freq_range=(1.0, 4.0), seed=50
        )
        s2, a2 = generate_dataset(
            n_channels=2, n_samples=150, n_anomalies=3,
            anomaly_types=("spike", "drop"), noise_level=0.1,
            freq_range=(1.0, 4.0), seed=50
        )
        for arr1, arr2 in zip(s1, s2):
            assert np.array_equal(arr1, arr2)
        assert a1 == a2

    def test_different_seeds_differ(self):
        s1, _ = generate_dataset(
            n_channels=2, n_samples=150, n_anomalies=2,
            anomaly_types=("spike",), noise_level=0.2,
            freq_range=(1.0, 4.0), seed=60
        )
        s2, _ = generate_dataset(
            n_channels=2, n_samples=150, n_anomalies=2,
            anomaly_types=("spike",), noise_level=0.2,
            freq_range=(1.0, 4.0), seed=70
        )
        any_diff = any(not np.array_equal(a, b) for a, b in zip(s1, s2))
        assert any_diff

    def test_anomaly_types_come_from_provided_tuple(self):
        types = ("flatline", "amplitude_shift")
        _, annotations = generate_dataset(
            n_channels=3, n_samples=250, n_anomalies=4,
            anomaly_types=types, noise_level=0.05,
            freq_range=(1.0, 5.0), seed=33
        )
        for ann in annotations:
            assert ann["type"] in types

    def test_injected_anomalies_actually_affect_signal(self):
        sig_clean, _ = generate_multichannel_signal(
            n_channels=2, n_samples=200, noise_level=0.0,
            freq_range=(1.0, 4.0), seed=42
        )
        sig_dirty, annotations = generate_dataset(
            n_channels=2, n_samples=200, n_anomalies=3,
            anomaly_types=("spike", "drop", "amplitude_shift"),
            noise_level=0.0, freq_range=(1.0, 4.0), seed=42
        )
        any_changed = False
        for ann in annotations:
            ch = ann["channel"]
            start = ann["start"]
            end = ann["end"]
            if not np.array_equal(sig_clean[ch][start:end], sig_dirty[ch][start:end]):
                any_changed = True
        assert any_changed

    def test_zero_anomalies_returns_clean_signal(self):
        signals, annotations = generate_dataset(
            n_channels=2, n_samples=100, n_anomalies=0,
            anomaly_types=("spike",), noise_level=0.1,
            freq_range=(1.0, 4.0), seed=77
        )
        assert annotations == []
        assert len(signals) == 2
        for ch in signals:
            assert ch.shape == (100,)

    def test_single_anomaly(self):
        _, annotations = generate_dataset(
            n_channels=3, n_samples=200, n_anomalies=1,
            anomaly_types=("spike",), noise_level=0.05,
            freq_range=(1.0, 4.0), seed=88
        )
        assert len(annotations) >= 1
        ann = annotations[0]
        assert ann["end"] <= 200
        assert ann["start"] >= 0
