"""Thin wrapper around pylablib's HighFinesse WLM binding."""
import logging

from pylablib.devices import HighFinesse

logger = logging.getLogger(__name__)


class Wavemeter:
    """Connects to a HighFinesse wavemeter and reads its switcher channels."""

    def __init__(self, version=None, dll_path=None, channels=range(1, 9)):
        self.channels = list(channels)
        self.wlm = HighFinesse.WLM(version=version, dll_path=dll_path)

    def close(self):
        self.wlm.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    def read_frequencies(self):
        """Read frequencies (Hz) for every enabled switcher channel.

        Loops over `self.channels` (1-8); a channel is only queried if
        `is_switcher_channel_enabled` reports it as enabled in the
        wavemeter's switcher configuration. Channels that are disabled, or
        whose reading comes back invalid (over/underexposed, no signal,
        etc.), are omitted from the result.

        Returns a dict mapping channel number -> frequency in Hz.
        """
        readings = {}
        for channel in self.channels:
            if not self.wlm.is_switcher_channel_enabled(channel):
                continue
            freq = self.wlm.get_frequency(channel, error_on_invalid=False)
            if isinstance(freq, str):
                logger.warning("channel %d: invalid reading (%s)", channel, freq)
                continue
            readings[channel] = freq
        return readings
