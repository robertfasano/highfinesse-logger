"""InfluxDB writer for wavemeter readings."""
import logging
import os

from influxdb_client import InfluxDBClient, Point
from influxdb_client.client.write_api import SYNCHRONOUS

logger = logging.getLogger(__name__)


class InfluxWriter:
    """Writes wavemeter channel readings to InfluxDB.

    url/org/token follow the INFLUX_URL / INFLUX_ORG / INFLUX_TOKEN
    environment variables when not given explicitly, so credentials don't
    need to live in config.yaml.
    """

    def __init__(self, bucket, measurement="wavemeter", url=None, org=None, token=None):
        self.bucket = bucket
        self.measurement = measurement
        self.org = org or os.environ.get("INFLUX_ORG", "yblab")
        url = url or os.environ.get("INFLUX_URL", "http://localhost:8086")
        token = token or os.environ.get("INFLUX_TOKEN")
        if not token:
            raise ValueError(
                "InfluxDB token not set (config influx.token or INFLUX_TOKEN env var)"
            )
        self.client = InfluxDBClient(url=url, token=token, org=self.org)
        self.write_api = self.client.write_api(write_options=SYNCHRONOUS)

    def close(self):
        self.client.close()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()

    def write(self, readings):
        """Write a dict of {channel: frequency_hz} as one point per channel."""
        points = [
            Point(self.measurement)
            .tag("channel", str(channel))
            .field("frequency_hz", float(freq))
            for channel, freq in readings.items()
        ]
        if not points:
            return
        self.write_api.write(bucket=self.bucket, org=self.org, record=points)
        logger.debug("wrote %d point(s) to %s", len(points), self.bucket)
