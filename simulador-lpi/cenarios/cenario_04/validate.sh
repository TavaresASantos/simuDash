#!/bin/bash
if ip route show | grep -q "^default"; then
    exit 0
else
    exit 1
fi