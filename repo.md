# b850_pre

## Repo简介

这是一个高尔夫模拟器数据分析工具，用于分析和可视化高尔夫挥杆数据。项目主要功能包括：

**项目名称**：Golf Analyzer - 高尔夫数据分析器

**主要功能**：
- 从CSV文件加载高尔夫挥杆数据
- 按球杆类型组织数据（Driver、Iron、Wood等）
- 计算各种性能指标（距离、球速、击球质量等）
- 生成统计分析和可视化图表
- 支持多会话数据聚合分析
- 提供球杆性能对比分析

**技术栈**：
- Python 3
- pandas - 数据处理
- numpy - 数值计算
- matplotlib - 数据可视化
- seaborn - 高级数据可视化

**项目结构**：
- `golf_analyzer.py` - 主程序文件，包含所有核心逻辑（848行）
- `data/` - 包含多个CSV格式的高尔夫挥杆数据文件
- `README.md` - 项目说明文档
- `requirements.txt` - Python依赖包列表
- `Dockerfile` 和构建脚本 - Docker 容器化支持

**数据格式**：
CSV文件包含以下字段：
- Club Type（球杆类型）
- Club Brand（球杆品牌）
- Club Model（球杆型号）
- Carry Distance（飞行距离）
- Total Distance（总距离）
- Ball Speed（球速）
- Launch Angle（发射角）
- Launch Direction（发射方向）
- Apex（最高点）
- Side Carry（侧向距离）
- Club Speed（杆头速度）
- Smash Factor（击球效率）
- Descent Angle（下降角）
- Attack Angle（攻击角）
- Club Path（杆头路径）
- Spin Rate（旋转率）
- Spin Axis（旋转轴）

**当前状态**：
- 所有功能集中在单个文件 `golf_analyzer.py` 中
- 使用命令行输出和matplotlib图表进行数据可视化
- 需要重构为多个文件以提高可维护性
- 需要创建GUI界面（使用Tkinter）进行数据可视化

## 题目Prompt

Help me refactor my golf analyzer into multiple files so it is easier to update certain things and see what goes together. Also, can you help me create a GUI for the data visualization? It should use Tkinter, and there should be a home page that allows users to choose one specific metric to view. Also, within each metric, there should be checkboxes to decide what data you want to see based on the club. For example, if you choose 7 iron and driver, it should just show the graph/data for those clubs.

## PR链接
https://github.com/1935Zz/b850_pre/pull/1
