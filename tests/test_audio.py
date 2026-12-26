import queue
import time
from types import SimpleNamespace

import numpy as np
import pytest

from app.core.audio_capture import AudioCapture


def test_no_microphone(monkeypatch):
    monkeypatch.setattr("app.core.audio_capture.sd.query_devices", lambda *args: {"max_input_channels": 0})
    with pytest.raises(RuntimeError, match="Aucun microphone"):
        AudioCapture().start()


def test_audio_overload_is_explicit():
    capture = AudioCapture()
    capture.queue = queue.Queue(maxsize=1)
    block = np.ones((512, 1), np.float32)
    capture._callback(block, 512, None, SimpleNamespace(input_overflow=False))
    capture._callback(block, 512, None, SimpleNamespace(input_overflow=False))
    with pytest.raises(RuntimeError, match="saturée"):
        capture.read()


def test_disconnect_timeout():
    capture = AudioCapture()
    capture.last_audio = time.monotonic() - 5
    with pytest.raises(RuntimeError, match="interrompu"):
        capture.read()


def test_stop_idempotent():
    capture = AudioCapture()
    assert capture.stop() == []
    assert capture.stop() == []


def test_stop_request_keeps_last_captured_block_before_stopping():
    import sounddevice as sd

    capture = AudioCapture()
    capture.request_stop()
    with pytest.raises(sd.CallbackStop):
        capture._callback(np.ones((512, 1), np.float32), 512, None, SimpleNamespace(input_overflow=False))
    last, _ = capture.queue.get_nowait()
    assert np.array_equal(last, np.ones(512, np.float32))
    capture._finished()
    assert not capture.failed.is_set()


def test_start_waits_for_first_callback_and_keeps_it(monkeypatch):
    import threading

    capture = AudioCapture()
    block = np.ones((512, 1), np.float32)
    monkeypatch.setattr("app.core.audio_capture.sd.query_devices", lambda *args: {
        "max_input_channels": 1, "default_samplerate": 16000
    })

    class Stream:
        def start(self):
            self.timer = threading.Timer(0.02, lambda: capture._callback(
                block, 512, None, SimpleNamespace(input_overflow=False)
            ))
            self.timer.start()

        def stop(self):
            self.timer.join()

        def close(self):
            pass

    monkeypatch.setattr("app.core.audio_capture.sd.InputStream", lambda **kwargs: Stream())
    capture.start()
    try:
        assert capture.audio_started.is_set()
        first, _ = capture.queue.get_nowait()
        assert np.array_equal(first, block[:, 0])
    finally:
        capture.stop()


def test_microphone_without_callbacks_is_closed_before_error(monkeypatch):
    capture = AudioCapture()
    calls = []
    monkeypatch.setattr("app.core.audio_capture.sd.query_devices", lambda *args: {
        "max_input_channels": 1, "default_samplerate": 16000
    })
    monkeypatch.setattr("app.core.audio_capture.sd.InputStream", lambda **kwargs: SimpleNamespace(
        start=lambda: None, stop=lambda: calls.append("stop"), close=lambda: calls.append("close")
    ))
    monkeypatch.setattr(capture.audio_started, "wait", lambda timeout: False)
    with pytest.raises(RuntimeError, match="ne fournit pas"):
        capture.start()
    assert capture.stream is None and calls == ["stop", "close"]

def test_logon_refreshes_stale_audio_devices(monkeypatch):
    import sounddevice as sd

    capture = AudioCapture()
    calls = []
    def open_stream():
        calls.append("open")
        if len(calls) == 1:
            raise sd.PortAudioError("no default input")
    monkeypatch.setattr(capture, "_open", open_stream)
    monkeypatch.setattr(capture.stop_signal, "wait", lambda delay: False)
    monkeypatch.setattr(sd, "_terminate", lambda: (calls.append("close"), setattr(sd, "_initialized", 0)))
    monkeypatch.setattr(sd, "_initialize", lambda: (calls.append("refresh"), setattr(sd, "_initialized", 1)))
    monkeypatch.setattr(sd, "_initialized", 1)
    capture.start()
    assert calls == ["open", "close", "refresh", "open"]


def test_logon_recovery_can_be_cancelled(monkeypatch):
    import sounddevice as sd

    capture = AudioCapture()
    def fail():
        capture.request_stop()
        raise sd.PortAudioError("no input")
    monkeypatch.setattr(capture, "_open", fail)
    monkeypatch.setattr(sd, "_terminate", lambda: pytest.fail("cancelled"))
    capture.start()


def test_manual_microphone_refresh(monkeypatch):
    from app.core import audio_capture

    calls = []
    sd = audio_capture.sd
    monkeypatch.setattr(sd, "_initialized", 1)
    monkeypatch.setattr(sd, "_terminate", lambda: calls.append("close"))
    monkeypatch.setattr(sd, "_initialize", lambda: calls.append("refresh"))
    monkeypatch.setattr(sd, "query_devices", lambda *args: {
        "max_input_channels": 1, "name": "Test microphone"
    })
    assert audio_capture.refresh_microphone() == "Test microphone"
    assert calls == ["close", "refresh"]


def test_manual_microphone_refresh_refuses_no_input(monkeypatch):
    from app.core import audio_capture

    sd = audio_capture.sd
    monkeypatch.setattr(sd, "_initialized", 0)
    monkeypatch.setattr(sd, "_initialize", lambda: None)
    monkeypatch.setattr(sd, "query_devices", lambda *args: {
        "max_input_channels": 0, "name": "No microphone"
    })
    with pytest.raises(RuntimeError, match="Aucun microphone"):
        audio_capture.refresh_microphone()
