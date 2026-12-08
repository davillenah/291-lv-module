"""The voltage-drop study has no design parameters of its own: every datum comes from the design basis, the load schedule and the feeder sizing."""
from lvharness.core.parameters import ParameterReader


def parse(raw):
    ParameterReader(raw, "voltage-drop")
    return raw
