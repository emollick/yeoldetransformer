#!/bin/sh
# the trainer as a WebAssembly module with SIMD; the page has the same arithmetic in JavaScript for browsers without it
set -e
clang --target=wasm32 -O3 -ffast-math -fno-builtin-memset -fno-builtin-memcpy -msimd128 -nostdlib -Wl,--no-entry -Wl,--export-memory -Wl,--initial-memory=3145728 -Wl,-z,stack-size=65536 -Wl,--strip-all -o trainer_wd.wasm train_wd.c
ls -l trainer_wd.wasm
