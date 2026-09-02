#!/bin/bash
PERMISSOES=$(stat -c "%A" /var/log/app/output.log)
if [[ "$PERMISSOES" == *r* ]]; then
    exit 0
else
    exit 1
fi