#!/bin/bash
# bash net.sh <workdir>: schematic -> XML netlist (private config) -> pad geometry
K="/c/Program Files/KiCad/10.0/bin"; N=JNX-NPG-1L; T="$1/net"; mkdir -p "$T"
python make_schematic.py && cp $N.kicad_{sch,pro} "$T/" && python kicad_config.py "$T/cfg" && (cd "$T"; rm -f $N.xml; KICAD_CONFIG_HOME="$T/cfg" timeout 30 "$K/kicad-cli.exe" sch export netlist --format kicadxml -o $N.xml $N.kicad_sch >/dev/null 2>&1) && cp "$T/$N.xml" . && timeout 30 "$K/python.exe" make_pcb.py base "$1"
