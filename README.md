Golf Simulator Translating Data

This is a data compiler that takes information about a golf swing based on a simulaters recordings
and determines several factors about said golf swing

The program takes in a CSV with multiple data points, which is in the following format:
"Club Type","Club Brand","Club Model","Carry Distance","Total Distance","Ball Speed","Launch Angle","Launch Direction","Apex","Side Carry","Club Speed","Smash Factor","Descent Angle","Attack Angle","Club Path","Club Data Est Type","Spin Rate","Spin Axis"

To get this to run:
1. Import csv data into the data folder
2. Ensure matplotlib, pandas, seaborn, and numpy are installed
3. Run golf_analyzer.py for basic test

The resulting data will show up on graphs and charts that visualize the data
so that people can see potential flaws.
