#!/bin/bash
if [ -f /root/deploy_key.pem ]; then
    exit 0
else
    exit 1
fi