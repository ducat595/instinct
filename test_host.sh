#!/bin/sh
set -eu
cd "$(dirname "$0")"
mkdir -p out
clang -std=c11 -O1 -g -fsanitize=address,undefined -Wall -Wextra -Werror face.c ifc1_bridge.c test_ifc1.c -o out/test_ifc1
out/test_ifc1
python3 test_resources.py
