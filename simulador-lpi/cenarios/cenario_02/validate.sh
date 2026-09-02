#!/bin/bash
if ! pgrep -f "bad_process" > /dev/null; then
    exit 0
else
    exit 1
fi