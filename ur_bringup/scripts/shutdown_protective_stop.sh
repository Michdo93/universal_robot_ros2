#!/bin/bash

# Get the list of processes containing "ros" in their names
processes=$(ps aux | grep ros | grep -v grep | awk '{print $2}')

# Loop through each process and kill it
for pid in $processes; do
    echo "Killing process with PID $pid"
    kill -9 $pid
done

echo "All processes containing 'ros' have been killed."
