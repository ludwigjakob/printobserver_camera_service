#!/bin/bash

NAME="printobserver_camera_service"

echo "Stopping old container..."

docker rm -f $NAME 2>/dev/null

echo "Building image..."

docker build \
  -t $NAME .

echo "Starting container..."

docker run \
  -d \
  --restart=always \
  --name $NAME \
  -e PRINTOBSERVER_DATA=/data \
  -v /home/printobserver/data:/data \
  -v /sys/bus/w1/devices:/sys/bus/w1/devices:ro \
  $NAME

echo "Container logs:"

docker logs -f $NAME