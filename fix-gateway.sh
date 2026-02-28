#!/bin/bash
# Fix Gateway security error by changing bind from 'lan' to 'local'

# Option 1: Change gateway bind mode (Recommended)
# Run this command in your terminal:
openclaw configure --section gateway

# When prompted, choose:
# - gateway.bind: change from "lan" to "local"
# - gateway.mode: keep as "local"

# Then restart gateway:
openclaw gateway restart

# Option 2: Quick fix - stop gateway and use localhost only
# If the above doesn't work:
# openclaw gateway stop
# Then add --url flag to all openclaw commands:
# openclaw agents list --url ws://127.0.0.1:18789 --token e8c0c252f8dfa507703477728c3c8dc284e799fbfbdec00b