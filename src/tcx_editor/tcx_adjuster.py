"""
@brief Helper functions to adjust TCX data.
@author Andrew
@date 02/17/2026
"""

import logging
from typing import List
import numpy as np
from tcxreader.tcxreader import TCXExercise
from tcxreader.tcx_track_point import TCXTrackPoint
from gps_route import GPSRoute

_logger = logging.getLogger(__name__)


def fit_trackpoints_to_route(
    route: GPSRoute, tcx: TCXExercise, use_tcx_elevation: bool = False
):
    """
    Adjusts the positions of the TCX trackpoints to fit the target route. Scales distance linearly to fit the total
    distance of the original TCX trackpoints to the route.

    :param route: The target GPS route to fit to.
    :param tcx: The TCXExercise object containing the trackpoints to adjust.
    :param use_gpx_elevation: If true keeps TCX elevation data even after location adjustments, uses elevation data
    from the GPX route. False by default.
    """

    # TODO: use tcx lap trackpoints to maintain laps (currenly lose lap data since we just use all trackpoints)

    # Scale factor to adjust the distance of the trackpoints to fit the route distance
    scale = route.total_distance / tcx.distance

    # Iterate through both the trackpoints and the route points to adjust the trackpoint positions

    target_distances = [trackpoint.distance * scale for trackpoint in tcx.trackpoints]

    # Linearly interpolate latitude and longitudes using numpy
    target_lats = np.interp(
        target_distances, route.distances, [point.lat for point in route.points]
    )
    target_longs = np.interp(
        target_distances, route.distances, [point.long for point in route.points]
    )
    for trackpoint, target_lat, target_long, target_distance in zip(
        tcx.trackpoints, target_lats, target_longs, target_distances
    ):
        trackpoint.latitude = target_lat
        trackpoint.longitude = target_long
        trackpoint.distance = target_distance

    # Do the same for elevation if using gpx elevation data
    if not use_tcx_elevation:
        try:
            target_elevations = np.interp(
                target_distances,
                route.distances,
                [point.elevation for point in route.points],
            )
            for trackpoint, target_elevation in zip(tcx.trackpoints, target_elevations):
                trackpoint.elevation = target_elevation
        except TypeError:
            _logger.warning(
                "GPX file does not contain elevation data. Keeping original TCX elevation data."
            )

    # Alternative interpolation method
    # interpolate_trackpoints(tcx.trackpoints, scale, route)

    # Fix overall distance and speeds based on new trackpoint positions
    tcx.distance = route.total_distance
    tcx.avg_speed *= scale
    # TODO recalculate max speed once there's smoothing


def interpolate_trackpoints(
    trackpoints: List[TCXTrackPoint], scale: float, route: GPSRoute
):
    """
    Alternative method of interpolating trackpoints over gps route, which avoids interpolating over distance twice for
    each coord. Edits trackpoints in place

    :param trackpoints: The list of TCX trackpoints to adjust.
    :param scale: The scale factor to adjust the distance of the trackpoints to fit the route distance.
    :param route: The target GPS route to fit to.
    :return: The list of adjusted TCX trackpoints.
    """
    gps_route_index = 1  # Start at the second point since we will be looking back at the previous point for interpolation
    for trackpoint in trackpoints:
        # Get the distance along gps route where the trackpoint should be
        target_distance = trackpoint.distance * scale

        # Get the first index of the gps route point where the distance is past the target distance
        # (Here we use the fact that both the trackpoints and route points are ordered by distance to iterate though each only once)
        while (
            gps_route_index < len(route.distances) - 1
            and route.distances[gps_route_index] < target_distance
        ):
            gps_route_index += 1

        if gps_route_index >= len(route.points):
            # In case gps route points and distances have different length, which should never happen
            raise ValueError("Invalid gps route. This is a developer bug.")

        # Linearly interpolate between the two gps route points to get the new trackpoint position
        prev_point = route.points[gps_route_index - 1]
        next_point = route.points[gps_route_index]

        distances = route.distances[gps_route_index - 1 : gps_route_index + 1]

        # If distances are the same (if there are duplicate points in the route), just use the first point to avoid division by zero
        if distances[0] == distances[1]:
            target_lat = prev_point.lat
            target_long = prev_point.long
        else:
            # interpolate over distance once to get the ratio between the two points, then use that ratio to interpolate the latitude and longitude
            interp_ratio = float(np.interp(target_distance, distances, [0, 1]))

            target_lat = prev_point.lat + interp_ratio * (
                next_point.lat - prev_point.lat
            )
            target_long = prev_point.long + interp_ratio * (
                next_point.long - prev_point.long
            )

        # Update trackpoint position to the new target position
        trackpoint.latitude = target_lat
        trackpoint.longitude = target_long

        # Update trackpoint cumulative distances
        trackpoint.distance = target_distance
