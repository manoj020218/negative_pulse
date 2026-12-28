"""Private KiCad config so kicad-cli stays fast on this PC: python kicad_config.py <folder>"""
import sys
from pathlib import Path
o=Path(sys.argv[1])/'10.0'; o.mkdir(parents=True,exist_ok=True); K='C:/Program Files/KiCad/10.0/share/kicad'
for kind,fold,ext,names in (('sym','symbols','kicad_sym','Connector_Generic Device Regulator_Linear Relay MCU_WCH_RiscV Switch Transistor_BJT Isolator power Mechanical'.split()),('fp','footprints','pretty','Resistor_SMD Capacitor_SMD Diode_SMD Package_SO Package_TO_SOT_SMD MountingHole'.split())):
    (o/f'{kind}-lib-table').write_text(f'({kind}_lib_table\n  (version 7)\n'+''.join(f'  (lib (name "{n}")(type "KiCad")(uri "{K}/{fold}/{n}.{ext}")(options "")(descr ""))\n' for n in names)+')\n')
