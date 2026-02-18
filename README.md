# TCX Editor
Editor For TCX Fitness Files

## Description

The purpose of this tool is mainly to fix semi-inaccurate gps data from smart watches.

Given a TCX file with inaccurate gps data, and a GPX file with the actual route taken, a new TCX file with its gps data modified to match the actual route is created.


The following features may be added in the future as well:

* Enable GPS fixing without a target GPX route
  * Add option to automatically snap GPS data to roads/walkways
  * Add option to automatically fit gps data to a 400 m track (or other sized track) given the lane being run in.
* Cropping activities
  * Including portions in the center of activity where the activity should have been paused.


## Getting Started

### Dependencies

* python
* [numpy](https://numpy.org/) (```pip install numpy```)
* [tcxreader](https://github.com/alenrajsp/tcxreader) (```pip install tcxreader```)
* [gpxpy](https://pypi.org/project/gpxpy/) (```pip install gpxpy```)

### Installing
Clone the Repository:
<br>
``` git clone https://github.com/fozzy-b/tcx-editor.git```


### Getting a GPX File

In order to fix the innacurate GPS data in the TCX file, you need to additionally provide a GPX file with the route that was actually taken. When running the script, the GPS data in the TCX file will be revised so that it matches the route in the GPX file.

GPX files can be made easily using online tools such as [on the go maps](onthegomap.com).

The latitude, longitude, and (optionally) elevation data from points from the GPX file will be used.

### Executing the Program

Navigate to the Package Directory:
<br>
```cd tcx-editor/src/tcx_editor```

Run the ```./tcx_editor``` script

Basic example usage:
<br>
```./tcx_editor --tcx "~/Downloads/input.tcx" --gpx "~/Downloads/actual_route.gpx" -o "~/Downloads/output.tcx"```

Here the gps trackpoints in the ```input.tcx``` are revised to match the route in ```actual_route.gpx``` and output to ```output.tcx```.

The full CLI is outlined below (and can be found using ```./tcx_editor --help```).

### CLI

<table>
  <tr>
    <th>Arg</th>
    <th>Value(s)</th>
    <th>Desription</th>
  </tr>
  <tr>
    <td><code>--tcx</code></td>
    <td></td>
    <td>Path to the TCX file being modified.</td>
  </tr>
  <tr>
    <td><code>--gpx</code></td>
    <td></td>
    <td>Path to the GPX file, containing the actual route.</td>
  </tr>
  <tr>
    <td><code>-o</code>, <code>--output-file</code></td>
    <td></td>
    <td>Path to export the output TCX file. Default is 'exported.tcx' (in current folder).</td>
  </tr>
  <tr>
    <td><code>--snap</code></td>
    <td></td>
    <td>Snaps gps data to the actual route. Default mode. (NOT IMPLEMENTED YET)</td>
  </tr>
  <tr>
    <td><code>--fit</code></td>
    <td></td>
    <td>Evenly distributes gps data along the actual route.</td>
  </tr>
  <tr>
    <td><code>--create-loop</code></td>
    <td></td>
    <td> Creates a loop using actual gps route from GPX file (if gpx only has the out of an out and back). (applies when using <code>--fit</code> option).</td>
  </tr>
  <tr>
    <td><code>--switch-direction</code></td>
    <td></td>
    <td>Switches the direction of the GPX route (only used in fit mode). </td>
  </tr>
  <tr>
    <td><code>--num-loops</code></td>
    <td>Integer >= 1</td>
    <td> Repetitions of a loop. Default 1. (applies when using <code>--fit</code> option).</td>
  </tr>
  <tr>
    <td><code>--smoothing</code></td>
    <td>Integer 1-10</td>
    <td> Level of smoothing to apply to adjusted tcx trackpoints. (Affects smoothness of pace along route, not the route itself) (NOT IMPLEMENTED YET)</td>
  </tr>
  <tr>
    <td><code>--use-tcx-elevation</code></td>
    <td></td>
    <td>Uses original TCX elevation data instead of revising elevation data based on what's in the gpx file. (Use this if gpx has no or inaccurate elevation data)</td>
  </tr>
  <tr>
    <td><code>--include-missing-gps</code></td>
    <td></td>
    <td>Uses tcx trackpoints that are missing GPS data but still have distance data. (only works in fit mode).</td>
  </tr>
</table>


## License

This project is licensed under the MIT License - see the LICENSE.md file for details
