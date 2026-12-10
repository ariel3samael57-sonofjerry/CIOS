#!/bin/sh
set -e
python3 -m venv cios-toolchain
. cios-toolchain/bin/activate
pip install --upgrade pip
pip install matplotlib
