#!/bin/sh
set -e
cd "$(dirname "$0")"
E="$(cd $HOME/Documents/KiCad/openEMS && pwd)"
export DYLD_LIBRARY_PATH="$E/native/lib:/opt/homebrew/lib"
export OPENEMS_INSTALL_PATH="$E/native"
export CSXCAD_INSTALL_PATH="$E/native"
export MPLCONFIGDIR="$PWD/mpl"
exec "$E/env/bin/python" -u model2.py "$@"
