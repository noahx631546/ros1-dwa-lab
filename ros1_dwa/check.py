"""Offline component checks. Does not require ROS."""
import ast, pathlib, math, yaml, xml.etree.ElementTree as ET
from scripts.lab import advance, grid, clearance
root=pathlib.Path(__file__).resolve().parent
for name in ('package.xml','launch/demo.launch'):
    ET.parse(root/name)
for name in ('scripts/lab.py','run.sh'):
    assert b'\r' not in (root/name).read_bytes()
ast.parse((root/'scripts/lab.py').read_text(),feature_version=8)
nav=yaml.safe_load((root/'config/nav.yaml').read_text())
rviz=yaml.safe_load((root/'config/lab.rviz').read_text())
assert nav['local_costmap']['plugins']==nav['global_costmap']['plugins']
assert len(rviz['Visualization Manager']['Displays'])==7
for scene in range(3):
    data=grid(scene)
    assert len(data)==38400 and set(data)=={0,100}
    assert min(clearance(x,4,scene) for x in (1,11))>.3
    print(scene,data.count(100),'occupied cells')
assert grid(1)[76*240+70]==100
assert advance(1,4,0,1,0,1)==(2,4,0)
x,y,h=advance(0,0,0,1,1,math.pi/2)
assert abs(x-1)+abs(y-1)<1e-8
print('Offline checks passed')
