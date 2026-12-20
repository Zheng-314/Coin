# 数鉴古钱 · 中期演示版

本说明覆盖独立分支 feature/coin-photo-quality。答辩现场优先使用交付包里的离线实验演示，浏览器双击即可，页面使用预先计算的真实结果。需要上传自己的照片时才启动服务。请将项目解压到较短的路径，例如 D:\Coin，避免 Windows 路径长度限制。

## 本地运行

验证环境为 Windows、Python 3.12 和 Node.js 24。在项目根目录打开 PowerShell。首次安装需联网。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-demo.txt
.\.venv\Scripts\python.exe backend/init_local.py
.\.venv\Scripts\python.exe scripts/variety_split.py
.\.venv\Scripts\python.exe -m pytest backend/tests -q
.\.venv\Scripts\python.exe backend/export_replay.py coin-replay.html
$env:SECRET_KEY = [guid]::NewGuid().ToString()
.\.venv\Scripts\python.exe -m flask --app backend/app_new:create_app run --host 127.0.0.1 --port 5001
```

保留后端窗口，在项目根目录另开一个 PowerShell 窗口。源码包需要构建，若另有 dist 文件夹可直接跳过构建那一行。

```powershell
Set-Location frontend
npm ci --ignore-scripts --no-audit --no-fund
npm run build
npm run preview -- --host 127.0.0.1 --port 5173 --strictPort
```

访问 http://127.0.0.1:5173/authenticity ，先上传两次 img/0.jpg，再将其中一张换为 img/1.jpg。预期先拦截，再显示双面质检和未评级。访问 http://127.0.0.1:5001/api/health 检查后端。两个窗口按 Ctrl+C 停止。应用仅用于本地验证。用户库初始化不会创建默认管理员。精简版使用本地目录检索，无图谱关系数据时不生成虚构的边。

## 研究复核

检查范围为 data/processed/labels.csv，对应 31 类 6,076 对版别文件名记录。统计的是清单，未逐张检查裁剪图。与历史 Coin-50 实验、品相及分数任务、7,553 条搜索记录分开统计。

| 项目 | 旧版 c74b73f | 修复版 |
|---|---:|---:|
|训练与测试共有编号|629|0|
|训练与验证共有编号|614|0|
|验证与测试共有编号|0|0|
|未分配且未暂存|1,251|0|
|训练 / 验证 / 测试|4,258 / 907 / 903|4,246 / 911 / 911|
|测试覆盖类别|21|25|
|单列暂存|0|8|

两个旧构建脚本的第二次划分返回临时子集索引，却直接用于上级列表。新脚本校验正反面编号和唯一性，按类别及文件名排序，用固定种子 42 打乱，验证和测试各取约 15%，每类各至少一对。少于三对的六类收入 reserve.csv，暂不参与评测。编号互斥不能排除换号复拍、近重复照片和标签错误。应复核币名、面值和版别映射，特别是云南省造半圆等名称与目录面值不一致的样本。未复训，不能将历史准确率归于新划分。

运行 python scripts/variety_split.py 默认只检查，不一致时退出码非零。仅在核查标签后用 --rebuild 重新生成四张清单。原始汇总在 docs/variety-baseline.json，原始 CSV 可从 Git 历史 c74b73f 的 data/processed/splits 取回。执行 python backend/benchmark_quality.py 可重新计时，详见 docs/photo-quality.md。运行测试使用隔离数据库。

精简版不包含完整训练图、模型权重、云端密钥或外部数据库。YOLO、ONNX、在线问答、真伪评级及昇腾推理不在本次通过范围。完整训练环境需另行准备，演示无需安装它。访问原有 README 中的其他功能前请核实实际依赖。
