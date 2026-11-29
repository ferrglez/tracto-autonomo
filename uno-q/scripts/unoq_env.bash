# Cargar con source; no ejecutar como proceso hijo.
source /opt/ros/humble/setup.bash
source "$HOME/cascadia_ws/install/setup.bash"
export ROS_DOMAIN_ID=0
export ROS_LOCALHOST_ONLY=0
export RMW_IMPLEMENTATION=rmw_fastrtps_cpp
unset FASTDDS_DEFAULT_PROFILES_FILE
export FASTRTPS_DEFAULT_PROFILES_FILE="$HOME/ros2_config/fastdds_hotspot.xml"
