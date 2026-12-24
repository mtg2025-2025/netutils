#!/usr/bin/env python3
"""PreToolUse hook for the doc-drift-reviewer agent.

Allows file writes ONLY inside /workspace/docs/doc-drift/. Anything else is blocked.
Claude Code sends the planned tool call as JSON on stdin.
Exit 0 = allow. Exit 2 = block (the message goes back to the agent).
"""
import json
import os
import sys

ALLOWED_DIR = os.path.realpath("/workspace/docs/doc-drift")

try:
    event = json.load(sys.stdin)
    path = event["tool_input"]["file_path"]
except Exception:
    # If we can't read the request, block it (fail closed, not open).
    print("Blocked by doc-drift-reviewer policy: could not read the write request.", file=sys.stderr)
    sys.exit(2)

target = os.path.realpath(path)
if os.path.commonpath([target, ALLOWED_DIR]) == ALLOWED_DIR:
    sys.exit(0)

print(f"Blocked by doc-drift-reviewer policy: writes are only allowed inside "
      f"{ALLOWED_DIR}/, not {path}.", file=sys.stderr)
sys.exit(2)
