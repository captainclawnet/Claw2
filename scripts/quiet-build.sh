#!/usr/bin/env bash
# Runs a build command for the public release workflow without echoing its output.
# The game source is private and Actions logs in captainclawnet/Claw2 are public, so
# compiler output (which can quote source lines) is kept in a temporary file. On
# failure only diagnostic headlines are printed, with source excerpts removed.
set -uo pipefail
log="$(mktemp)"
trap 'rm -f "$log"' EXIT
"$@" >"$log" 2>&1
status=$?
if [[ $status -ne 0 ]]; then
    echo "::error::Build step failed with status $status. Diagnostic headlines:"
    grep -aE '(error|Error|ERROR|FAILED|fatal|undefined reference|Undefined symbols)' "$log" \
        | grep -avE '^[[:space:]]*[0-9]*[[:space:]]*\|' \
        | cut -c1-300 | head -n 80
else
    echo "Build step succeeded ($(grep -acE 'warning' "$log") warning lines hidden)."
fi
exit $status
