#!/bin/sh
# tüm insan parçalarını üret (4 çekirdek)
cd "$(dirname "$0")"; P=/opt/bpyenv/bin/python
for k in kafa govde uclar; do $P beden.py $k & done; wait
for i in 0 1 2 3; do $P kil.py hepsi $i 4 & done; wait
for i in 0 1 2 3; do $P giysi.py hepsi $i 4 & done; wait
for i in 0 1 2 3; do $P aksesuar.py $i & done; wait
