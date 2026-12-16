# LiDAR Visualizer

An interactive 2-D LiDAR / ray-casting visualizer. The project includes a Python (Pygame) implementation and a browser implementation.

## Python version

### Requirements
- Python 3.5+
- Pygame: `python3 -m pip install pygame`

### Run
From the `Python` directory:

```bash
python3 main.py
```

### Controls
- **Draw a wall:** while scanning is stopped, left-click once to set the start and left-click again to set the end. Right-click cancels drawing.
- **Select a target:** middle-click near a user-created wall. The selected wall is highlighted yellow.
- **Measure distance:** press Play. The live LiDAR distance to the selected wall is displayed in metres, based on the simulated scan's first intersection with that wall.
- **Show captured rays:** use the **Captured rays** toggle to show blue return paths from collision points back to the sensor. Outbound scan rays transition from white to red as they approach an obstacle, and collision points are highlighted red.
- **Toggle outer walls:** use the **Outer walls** toggle to show or hide the four room boundary walls. When hidden, the LiDAR scan also ignores those boundaries.
- **Move the sensor:** while playing, move the mouse.
- **Reset:** clears user-created walls and the selected target.

The distance is a simulated 2-D line-of-sight range, not a measurement from physical LiDAR hardware. The scale maps the room width to 500 metres, matching the original visualizer's graph convention.

## Browser version
Open `index.html` in a browser. The additions in this update apply to the Python version.
