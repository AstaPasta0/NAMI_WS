#!/bin/bash
echo "Saving S.L.A.M. Map to Nami's Memory..."
ros2 run nav2_map_server map_saver_cli -f room_map --ros-args -p use_sim_time:=true
echo "Map Saved Successfully! Check RViz to confirm."
