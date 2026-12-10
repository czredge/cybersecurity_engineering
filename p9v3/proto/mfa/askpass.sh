#!/bin/sh
# answers sshd's TOTP prompt with whatever is in $CODEFILE (empty = no code)
cat "$CODEFILE" 2>/dev/null
