set -e
python cell.py
cd ../RevW
sh outputs.sh
python fit.py >fit.log
cd ../FullEM
python shell.py
python solid.py
