#!/bin/bash

sudo pkill Xorg

while pgrep Xorg >/dev/null; do
    sleep 0.1
done

