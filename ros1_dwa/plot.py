"""Generate a navigation figure from the most recent successful CSV per scene."""
from pathlib import Path
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scripts.lab import MAPS

root = Path(__file__).parent / 'results'
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'DejaVu Sans']
plt.rcParams['axes.unicode_minus'] = False
fig, axes = plt.subplots(3, 1, figsize=(10, 19), constrained_layout=True)
fig.suptitle('ROS 1   /   DWA 局部路径规划实测', fontsize=19, weight='bold')
for i, title in enumerate(['空旷基准','交错障碍','狭窄通道']):
    ax = axes[i]
    for file in sorted(root.glob(f'scene{i}_*.csv'), reverse=True):
        with file.open() as f:
            rows = list(csv.DictReader(f))
        if rows and rows[-1]['status']=='SUCCEEDED':
            break
    else:
        raise ValueError(title)
    p = rows[-1]
    print(file.name, p)
    ax.set(xlim=(0,12),ylim=(0,8),aspect='equal',xticks=range(13),ylabel='y (m)')
    ax.set_axisbelow(True)
    ax.grid(color='#e4eaf0')
    for x,y,r in MAPS[i]:
        ax.add_patch(plt.Circle((x,y), r+.25,color='#dce4eb'))
        ax.add_patch(plt.Circle((x,y), r,color='#344e64'))
    ax.plot([float(q['x']) for q in rows],[float(q['y']) for q in rows],lw=2.5,color='#087cb6')
    ax.scatter([1],[4],s=60,c='#087cb6',zorder=5)
    ax.scatter([11],[4],s=135,marker='*',color='#d9691c',zorder=5)
    ax.set_title(f"{title}     {float(p['time_s']):.2f} s     路程 {float(p['length']):.2f} m     最小净距 {float(p['min_gap']):.3f} m",loc='left',fontsize=13)
axes[-1].set_xlabel('x (m)     蓝线为车体中心轨迹，星号为目标，灰色外圈表示车体半径对应的避障范围')
fig.savefig(root/'DWA.png',dpi=155)

