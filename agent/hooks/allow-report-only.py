#!/usr/bin/env python3
"""PreToolUse hook for the test-reporter agent.

Allows file writes ONLY to the test report. Anything else is blocked.
Claude Code sends the planned tool call as JSON on stdin.
Exit 0 = allow. Exit 2 = block (the message goes back to the agent).
"""
import json
import os
import sys

ALLOWED = os.path.realpath("/workspace/agent/reports/test-summary.md")

try:
    event = json.load(sys.stdin)
    path = event["tool_input"]["file_path"]
except Exception:
    # If we can't read the request, block it (fail closed, not open).
    print("Blocked by test-reporter policy: could not read the write request.", file=sys.stderr)
    sys.exit(2)

if os.path.realpath(path) == ALLOWED:
    sys.exit(0)

print(f"Blocked by test-reporter policy: writes are only allowed to "
      f"{ALLOWED}, not {path}.", file=sys.stderr)
sys.exit(2)
