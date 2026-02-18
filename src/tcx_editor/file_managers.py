"""
@brief Code to parse and manage data from TCX and GPX files
@author Andrew
@date 02/16/2026
"""

import gpxpy
import os

from gpxpy.gpx import GPX
from tcxreader.tcxreader import TCXReader, TCXExercise


def parse_tcx(
    tcx_reader: TCXReader, tcx_filepath: str, include_missing_gps: bool = False
) -> TCXExercise:
    """
    Parses a TCX file and extracts relevant data.

    :param tcx_path: Path to the TCX file
    :param include_missing_gps: If True, include trackpoints that are missing GPS data but still have distance data
    :return: Parsed data from the TCX file
    """
    tcx = tcx_reader.read(
        os.path.expanduser(tcx_filepath), only_gps=not include_missing_gps
    )

    # If including trackpoints with missing GPS data, we need to filter out trackpoints that are missing distance data
    # (If a trackpoint has gps data, we assume it also has distance data)
    if include_missing_gps:
        tcx.trackpoints = [tp for tp in tcx.trackpoints if tp.distance is not None]

    return tcx


def parse_gpx(gpx_filepath: str) -> GPX:
    """
    Parses a GPX file and extracts relevant data.

    :param gpx_path: Path to the GPX file
    :return: Parsed data from the GPX file
    """
    with open(os.path.expanduser(gpx_filepath), "r") as gpx_file:
        return gpxpy.parse(gpx_file)
