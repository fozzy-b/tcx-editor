"""
@brief Code to create and manage the target route based on the GPX data and user arguments.
@author Andrew
@date 02/16/2026
"""

import logging
from typing import List, NamedTuple
from enum import Enum
from gpxpy.geo import distance
from gpxpy.gpx import GPX

_logger = logging.getLogger(__name__)


# TODO theres probably a better place for this
class Mode(Enum):
    SNAP = 0
    FIT = 1


class GPSPoints(NamedTuple):
    lat: float
    long: float
    elevation: float

    def distance_2d(self, other: "GPSPoints") -> float:
        return distance(
            self.lat, self.long, 0, other.lat, other.long, 0, haversine=False
        )

    def distance_3d(self, other: "GPSPoints") -> float:
        return distance(
            self.lat,
            self.long,
            self.elevation,
            other.lat,
            other.long,
            other.elevation,
            haversine=False,
        )


class GPSRoute:
    """
    Class for a simple GPS Route using GPX data.

    Attributes:
        points (List[GPSPoints]): List of GPS points in the route.
        distances (List[float]): Cumulative distances at each point in the route (in meters).
        total_distance (float): Total distance of the route (in meters).
    """

    def __init__(
        self,
        gpx: GPX,
        mode: Mode,
        create_loop: bool,
        switch_direction: bool,
        num_loops: int,
    ):
        """
        Creates the target route based on the GPX data and user arguments.

        :param gpx: Parsed GPX data
        :param mode: The mode of fitting inaccurate data to the actual route
        :param create_loop: Whether to create a loop from the GPX data
        :param switch_direction: Whether to switch the direction of the GPX route
        :param num_loops: Number of loops done on the gpx route
        :return: The target route as a list of points, and the total distance of the route
        """
        self.points = self._get_points(gpx)

        # Update route points based on user arguments
        # Note: Yes this adds to memory usage, but it's so much simpler than changing how we fit the tcx data to the route
        if mode == Mode.FIT:
            if switch_direction:
                self._switch_direction()
            if create_loop:
                self._create_loop()
            if num_loops > 1:
                self._loop_over(num_loops)

        # Compute cumulative distances along the route after point modifications
        self.distances = self._compute_distances()

        # Get total distance of the route by taking the last cumulative distance
        self.total_distance = self.distances[-1] if self.distances else 0

    def _get_points(self, gpx: GPX) -> List[GPSPoints]:
        """
        Gets list points of latitude longitude (and elevation) from the GPX data.

        :param gpx: GPX data
        :return: List of gps points with latitude, longitude, and elevation
        """
        return [
            GPSPoints(gpx_point.latitude, gpx_point.longitude, gpx_point.elevation)
            for track in gpx.tracks
            for segment in track.segments
            for gpx_point in segment.points
        ]

    def _compute_distances(self) -> List[float]:
        """
        Computes the cumulative distance along the route at each point, using 2D distance between points.

        TODO: Maybe need to use 3D distance here, TBD on what GPX/TCX files normally do.
        """
        distances = [0]
        for i in range(1, len(self.points)):
            distances.append(
                distances[-1] + self.points[i - 1].distance_2d(self.points[i])
            )
        return distances

    def _switch_direction(self):
        """
        Switches the direction of the route points by reversing their order.
        """
        self.points.reverse()

    def _create_loop(self):
        """
        Creates a loop from the route by appending the reverse of the route to itself.
        """
        # Add reverse of points to itself (Avoiding duplication of the last point)
        self.points = self.points + self.points[-2::-1]

    def _loop_over(self, num_loops: int):
        """
        Loops over the route a specified number of times by repeating the points and distances.

        :param num_loops: Number of times to loop over the route.
        """
        if num_loops <= 1:
            _logger.warning(
                "Number of loops must be greater than 1 to loop over the route."
            )
            return

        # Revise route points to repeat num_loops times
        self.points *= num_loops
