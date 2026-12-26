set -e
cd "$(dirname "$0")"
E="$(cd $HOME/Documents/KiCad/openEMS && pwd)"
export DYLD_LIBRARY_PATH="$E/native/lib:/opt/homebrew/lib" OPENEMS_INSTALL_PATH="$E/native" CSXCAD_INSTALL_PATH="$E/native" MPLCONFIGDIR="$PWD/mpl"
"$E/env/bin/python" -u model.py "$@"
