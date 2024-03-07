#!/bin/bash

# Get the list of processes containing "ros" in their names
processes=$(ps aux | grep ros | grep -v grep | awk '{print $2}')

# Loop through each process and kill it
for pid in $processes
do
    echo "Killing process with PID $pid"
    sudo kill -9 $pid
done

docker-compose down /home/theconstruct/catkin_ws/src/ros1_bridge_docker/docker-compose.yaml

echo "All processes containing 'ros' have been killed."

