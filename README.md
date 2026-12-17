# ROS 1 动态窗口法局部路径规划实验

用 ROS Noetic、move_base 和 RViz 观察小车如何绕过障碍物，并用 CSV 比较行驶轨迹、线速度和车身净距。另附无需 ROS 的网页演示，便于逐步查看速度采样和候选轨迹。

实验选题参考 [WHEELTEC 局部路径规划教学视频](https://www.bilibili.com/video/BV1L5411g7Vn/)。地图和实验参数自行设计。模拟器使用静态地图和理想里程计，只用于仿真。

## ROS 仿真

参考环境为 Ubuntu 20.04、ROS 1 Noetic、Python 3。Noetic 已结束维护，建议使用独立的教学环境。需预装 ROS 基础环境、move_base、navfn、dwa_local_planner、tf2_ros 和 RViz。完整依赖见 [package.xml](ros1_dwa/package.xml)。

在仓库根目录执行，默认使用交错障碍场景。每轮结束后按 Ctrl+C，再启动下一轮。

```bash
bash ros1_dwa/run.sh scene:=1
bash ros1_dwa/run.sh scene:=0
bash ros1_dwa/run.sh scene:=2
```

- 使用 WSL 2 和 WSLg 时，若已安装名为 Ubuntu-20.04 的发行版和上述依赖，可双击 ros1_dwa/start.cmd。
- 无图形桌面时在命令末尾加 rviz:=false。手动选点时加 auto:=false，在 RViz 中使用 2D Nav Goal。
- 绿色为全局参考路径，紫色为采样点云，橙色为局部规划轨迹，蓝色为实际行驶路径。
- 自动模式下，CSV 末行 status 为 SUCCEEDED 表示到达。脚本将新数据写入 ros1_dwa/results。仿真启动前请确保本地 ROS 端口 11311 空闲，避免与其他机器人共用控制话题。

## 三组运行记录

起点为 (1, 4) m，目标为 (11, 4) m，车身半径 0.25 m。净距按车身边缘到最近障碍物或地图边界的距离计算。以下每组取一次运行，耗时会随系统调度变化。

| scene | 场景 | 耗时 (s) | 路程 (m) | 最小净距 (m) |
| --- | --- | ---: | ---: | ---: |
| 0 | 空旷地图 | 15.13 | 9.83 | 0.750 |
| 1 | 交错障碍 | 17.53 | 10.78 | 0.453 |
| 2 | 狭窄通道 | 19.93 | 12.07 | 0.384 |

狭窄通道场景中小车从下方绕行到达目标。仅凭行驶轨迹无法确认是全局还是局部规划最先决定绕行。

[原始数据](ros1_dwa/results) · [导航参数](ros1_dwa/config/nav.yaml) · [小车仿真程序](ros1_dwa/scripts/lab.py) · [下载后用浏览器打开的交互笔记](ros1_dwa/ROS1_DWA入门笔记.html)

![三种场景的实际轨迹](ros1_dwa/results/DWA.png)

## 网页演示与测试

下载或克隆后双击 web/index.html。网页版使用简化的评分函数，权重与 ROS 参数不能直接比较。详见 [实验说明](web/实验说明.md)。

在仓库根目录使用 Python 3.8+ 和 PyYAML 检查地图与运动模型。使用 Node.js 运行网页算法的 9 组测试，测试会重新生成 web/results 的样例文件。

```bash
python3 ros1_dwa/check.py
cd web
node test.js
node plot.js
```

如需重绘 ROS 结果图，安装 Matplotlib 和中文字体后从仓库根目录运行 python3 ros1_dwa/plot.py。脚本选取每个场景最新的成功记录，更新 DWA.png。
