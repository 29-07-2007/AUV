# Advanced 3D Underwater AUV Control and Acoustic Communication Visualization System

## Overview
This Python desktop application simulates an Autonomous Underwater Vehicle (AUV) operating below a surface research vessel. The simulator includes 3D visualization, mission waypoint planning, telemetry plotting, acoustic communication modeling, and event logging.

## Installation
1. Create a Python virtual environment:
   ```bash
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the application:
   ```bash
   python app\main.py
   ```

## Architecture
- `app/main.py`: entrypoint
- `app/ui/`: PyQt6 user interface widgets
- `app/simulation/`: mission, communication, and navigation simulation modules
- `app/visualization/`: network model visualization

## Notes
The current version provides a grounded architecture and placeholder 3D rendering in PyOpenGL. Additional refinements for sophisticated water effects, acoustic wavefronts, and mission autonomy can be added incrementally.
