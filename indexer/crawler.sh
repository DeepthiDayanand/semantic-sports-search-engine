#!/bin/bash

# verify number of arguments
if [ "$#" -ne 4 ]; then
    echo "Usage: $0 <seed-file> <max-depth> <time-limit> <output-file.json>"
    exit 1
fi

SEED_FILE=$1
MAX_DEPTH=$2
TIME_LIMIT=$3
OUTPUT_FILE=$4

if [ ! -f "$SEED_FILE" ]; then
    echo "Error: Seed file '$SEED_FILE' not found!"
    exit 1
fi

# reading seed urls separated by space
SEED_URLS=$(tr '\n' ' ' < "$SEED_FILE")

python3 crawler.py "$SEED_URLS" "$MAX_DEPTH" "$TIME_LIMIT" "$OUTPUT_FILE"
