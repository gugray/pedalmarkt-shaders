#!/bin/bash

sudo pkill login

while ! pgrep Xorg >/dev/null; do
    sleep 0.1
done

xhost +local:
