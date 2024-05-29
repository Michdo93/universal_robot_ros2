#!/bin/bash

# Get the list of processes containing "ros" in their names
processes=$(ps aux | grep ros | grep -v grep | awk '{print $2}')

# Loop through each process and kill it
for pid in $processes
do
    echo "Killing process with PID $pid"
    kill -9 $pid
done

# Kill the process named "protective_stop_reset.py"
p_pid=$(ps aux | grep protective_stop_reset.py | grep -v grep | awk '{print $2}')
if [ ! -z "$p_pid" ]; then
    echo "Killing protective_stop_reset.py with PID $p_pid"
    kill -9 $p_pid
else
    echo "protective_stop_reset.py is not running."
fi

docker compose -f /home/theconstruct/catkin_ws/src/ros1_bridge_docker/docker-compose.yaml down &

echo "All processes containing 'ros' and 'protective_stop_reset.py' have been killed."

