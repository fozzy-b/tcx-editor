"""
@brief CLI for TCX Editor
@author Andrew
@date 02/16/2026
"""

import argparse


# Helper function to create the argument parser
def create_parser():
    parser = argparse.ArgumentParser(
        prog="tcx-editor", description="tcx-editor command line interface"
    )

    # Args for the tcx and gpx file paths
    parser.add_argument(
        "--tcx", required=True, help="Path to the TCX file being modified."
    )
    parser.add_argument(
        "--gpx",
        required=True,
        help="Path to the GPX file, containing the actual route.",
    )

    # Arg for output tcx file path
    parser.add_argument(
        "-o",
        "--output-filepath",
        default="exported.tcx",
        help="Path to export the output TCX file. Default is 'exported.tcx'",
    )

    # Arguments for different modes of fitting inaccurate data to the actual route
    group = parser.add_mutually_exclusive_group()
    group.add_argument(
        "--snap",
        action="store_true",
        help="Snaps gps data to the actual route. Default mode.",
    )
    group.add_argument(
        "--fit",
        action="store_true",
        help="Evenly distributes gps data along the actual route.",
    )

    # Args for handling tcx data
    parser.add_argument(
        "--include-missing-gps",
        action="store_true",
        help="Uses tcx trackpoints that are missing GPS data but still have distance data. (only works in fit mode)",
    )

    # Args for modifying the target route in fit mode
    parser.add_argument(
        "--create-loop",
        action="store_true",
        help="Turns target route into a loop using GPX data (if gpx only has the out of an out and back). (only used in fit mode)",
    )
    parser.add_argument(
        "--switch-direction",
        action="store_true",
        help="Switches the direction of the GPX route. (only used in fit mode)",
    )
    parser.add_argument(
        "--num-loops",
        type=int,
        default=1,
        help="Number of loops done on a gpx routes. (only used in fit mode)",
    )

    # Args for modifying tcx data
    parser.add_argument(
        "--use-tcx-elevation",
        action="store_true",
        help="Uses original TCX elevation data instead of revising elevation data based on what's in the gpx file.",
    )
    # parser.add_argument(
    #     "--virtual",
    #     action="store_true",
    #     help="Sets output file to be virtual. (You can use this if you want to remap your route onto a virtual route of the same length.)",
    # )

    return parser


# Helper function to parse arguments and set defaults
def parse_args(argv) -> argparse.Namespace:
    parser = create_parser()
    args = parser.parse_args(argv)

    # Set mode to snap by default if neither snap or fit arg provided
    if not (args.snap or args.fit):
        args.snap = True

    return args
