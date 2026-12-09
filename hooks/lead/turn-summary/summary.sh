#!/usr/bin/env bash
# Appends each turn that ends to turns.jsonl (one line each) and keeps a running count in turns.count.
set -eu
tr -d '\n' >> turns.jsonl
printf '\n' >> turns.jsonl
count=$(cat turns.count 2>/dev/null || echo 0)
echo $((count + 1)) > turns.count
echo "turns so far: $((count + 1))"
