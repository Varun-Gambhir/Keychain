set -e
cd "$(dirname "$0")"
E="$(cd ../../../KiCad/openEMS && pwd)"
export DYLD_LIBRARY_PATH="$E/native/lib:/opt/homebrew/lib" OPENEMS_INSTALL_PATH="$E/native" CSXCAD_INSTALL_PATH="$E/native" MPLCONFIGDIR="$E/mpl"
"$E/env/bin/python" -u model.py "$1" "${2:-0}" 0 > "$1.log" 2>&1
