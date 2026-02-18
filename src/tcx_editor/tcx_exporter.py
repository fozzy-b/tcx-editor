"""
@brief Code to export a TCXExercise back to a TCX file.
@author Andrew
@date 02/17/2026
"""

import os
import xml.etree.ElementTree as ET

from tcxreader.tcxreader import TCXExercise


xml_namespaces = {
    "tcx": "http://www.garmin.com/xmlschemas/TrainingCenterDatabase/v2",
    "ActivityExtension": "http://www.garmin.com/xmlschemas/ActivityExtension/v2",
    "xsi": "http://www.w3.org/2001/XMLSchema-instance",
}


def export_tcx(tcx: TCXExercise, filename: str = "exported.tcx", virtual: bool = False):
    """
    Exports a TCXExercise object back to a TCX file.

    :param tcx: The TCXExercise object to export.
    :param filename: The name of the output TCX file.
    :param virtual: Whether to set the output TCX file as virtual (i.e. for use with a virtual route). False by default.
    """

    # Create the root element
    root = ET.Element("TrainingCenterDatabase", xmlns=xml_namespaces["tcx"])

    # Create the Activities element
    activities = ET.SubElement(root, "Activities")

    # Create the Activity element
    activity = ET.SubElement(activities, "Activity", Sport=tcx.activity_type)

    # Get start time in iso format
    start_time = tcx.start_time.isoformat()

    # Create the Id element (just use lap start time since TCXReader doesn't extract ID)
    id_elem = ET.SubElement(activity, "Id")
    id_elem.text = start_time

    # Create the Lap element
    # Currently we just put all trackpoints in one lap
    lap = ET.SubElement(activity, "Lap", StartTime=start_time)

    # Add lap metadata (currently just for whole route since were not processing original laps)
    lap_time = ET.SubElement(lap, "TotalTimeSeconds")
    lap_time.text = str(tcx.duration)

    lap_distance = ET.SubElement(lap, "DistanceMeters")
    lap_distance.text = str(tcx.distance)

    lap_max_speed = ET.SubElement(lap, "MaximumSpeed")
    lap_max_speed.text = str(tcx.max_speed)

    lap_calories = ET.SubElement(lap, "Calories")
    lap_calories.text = str(tcx.calories)

    lap_avg_hr = ET.SubElement(lap, "AverageHeartRateBpm")
    lap_avg_hr_value = ET.SubElement(lap_avg_hr, "Value")
    lap_avg_hr_value.text = str(tcx.hr_avg)

    lap_max_hr = ET.SubElement(lap, "MaximumHeartRateBpm")
    lap_max_hr_value = ET.SubElement(lap_max_hr, "Value")
    lap_max_hr_value.text = str(tcx.hr_max)

    lap_intensity = ET.SubElement(lap, "Intensity")
    lap_intensity.text = "Active"  # idk what this is but it was "Active" in a tcx file

    lap_cadence = ET.SubElement(lap, "Cadence")
    lap_cadence.text = str(tcx.cadence_avg)

    lap_trigger_method = ET.SubElement(lap, "TriggerMethod")
    lap_trigger_method.text = "Manual"  # Setting lap trigger to manual for simplicity

    # Create the Track element
    track = ET.SubElement(lap, "Track")

    # Create Trackpoint elements for each trackpoint in the TCXExercise
    for trackpoint in tcx.trackpoints:
        trackpoint_elem = ET.SubElement(track, "Trackpoint")

        time_elem = ET.SubElement(trackpoint_elem, "Time")
        time_elem.text = trackpoint.time.isoformat()

        position_elem = ET.SubElement(trackpoint_elem, "Position")
        lat_elem = ET.SubElement(position_elem, "LatitudeDegrees")
        lat_elem.text = str(trackpoint.latitude)
        long_elem = ET.SubElement(position_elem, "LongitudeDegrees")
        long_elem.text = str(trackpoint.longitude)

        altitude_elem = ET.SubElement(trackpoint_elem, "AltitudeMeters")
        altitude_elem.text = str(trackpoint.elevation)

        distance_elem = ET.SubElement(trackpoint_elem, "DistanceMeters")
        distance_elem.text = str(trackpoint.distance)

        heart_rate_elem = ET.SubElement(trackpoint_elem, "HeartRateBpm")
        heart_rate_value_elem = ET.SubElement(heart_rate_elem, "Value")
        heart_rate_value_elem.text = str(trackpoint.hr_value)

        cadence_elem = ET.SubElement(trackpoint_elem, "Cadence")
        cadence_elem.text = str(trackpoint.cadence)

        sensor_state_elem = ET.SubElement(trackpoint_elem, "SensorState")
        sensor_state_elem.text = (
            "Present"  # Assuming all trackpoints have valid sensor data
        )

    # TODO TCXReader doesn't extract creator data so will need to get it ourselves if we want to include it in the output file.
    # Add Creator element
    # creator = ET.SubElement(activity, "Creator", xmlns_xsi=xml_namespaces["xsi"], xsi_type="Device_t")
    # name = ET.SubElement(creator, "Name")
    # name.text = TODO
    # unit_id = ET.SubElement(creator, "UnitId")
    # unit_id.text = TODO
    # product_id = ET.SubElement(creator, "ProductID")
    # product_id.text = TODO
    # version = ET.SubElement(creator, "Version")
    # version_major = ET.SubElement(version, "VersionMajor")
    # version_major.text = TODO
    # version_minor = ET.SubElement(version, "VersionMinor")
    # version_minor.text = TODO
    # build_major = ET.SubElement(version, "BuildMajor")
    # build_major.text = TODO
    # build_minor = ET.SubElement(version, "BuildMinor")
    # build_minor.text = TODO

    # Add Author element
    author = ET.SubElement(
        root, "Author", xmlns_xsi=xml_namespaces["xsi"], xsi_type="Application_t"
    )
    name = ET.SubElement(author, "Name")
    name.text = tcx.author.name
    build = ET.SubElement(author, "Build")
    version = ET.SubElement(build, "Version")
    version_major = ET.SubElement(version, "VersionMajor")
    version_major.text = str(tcx.author.version_major)
    version_minor = ET.SubElement(version, "VersionMinor")
    version_minor.text = str(tcx.author.version_minor)
    lang_id = ET.SubElement(author, "LangID")
    lang_id.text = "EN"
    part_number = ET.SubElement(author, "PartNumber")
    part_number.text = "XXX-XXXXX-XX"

    # Write the XML tree to a file
    tree = ET.ElementTree(root)
    tree.write(os.path.expanduser(filename), xml_declaration=True, encoding="utf-8")
