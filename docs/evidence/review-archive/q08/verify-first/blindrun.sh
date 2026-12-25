for d in first/S*; do id=${d#first/}; python3 -B frozen/check.py "$d" >raw1/$id.out 2>raw1/$id.err; echo "$id $?" >>raw1/status; done
