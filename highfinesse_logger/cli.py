"""Poll a HighFinesse wavemeter and log channel frequencies to InfluxDB.

Reads config.yaml, connects to the wavemeter, and logs to Influx.

Usage:
    python main.py --once --dry-run
    python main.py -v
"""
import argparse
import logging
import time

from .config import load_config
from .influx import InfluxWriter
from .wlm import Wavemeter

logger = logging.getLogger(__name__)


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", default="config.yaml", help="path to config.yaml")
    parser.add_argument("--once", action="store_true", help="poll once and exit")
    parser.add_argument(
        "--dry-run", action="store_true", help="read the wavemeter but don't write to Influx"
    )
    parser.add_argument("-v", "--verbose", action="store_true", help="enable debug logging")
    return parser.parse_args()


def main():
    args = parse_args()
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )

    config = load_config(args.config)
    wlm_config = config["wavemeter"]
    influx_config = config["influx"]
    interval = config.get("polling", {}).get("interval", 1.0)

    wavemeter = Wavemeter(
        version=wlm_config.get("version"),
        dll_path=wlm_config.get("dll_path"),
        channels=wlm_config.get("channels", range(1, 9)),
    )
    writer = (
        None
        if args.dry_run
        else InfluxWriter(
            bucket=influx_config["bucket"],
            measurement=influx_config.get("measurement", "wavemeter"),
            url=influx_config.get("url"),
            org=influx_config.get("org"),
            token=influx_config.get("token"),
        )
    )

    try:
        while True:
            readings = wavemeter.read_frequencies()
            for channel, freq in sorted(readings.items()):
                logger.info("channel %d: %.6f THz", channel, freq / 1e12)
            if writer is not None:
                writer.write(readings)
            if args.once:
                break
            time.sleep(interval)
    finally:
        wavemeter.close()
        if writer is not None:
            writer.close()


if __name__ == "__main__":
    main()
