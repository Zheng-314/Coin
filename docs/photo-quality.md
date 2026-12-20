# 双面照片质检与本地验证

在项目根目录运行以下 PowerShell 命令。使用已安装项目依赖的 Python 环境。初始化程序不会重建已有 item 表，也不会生成默认管理员账号。

```powershell
$env:SECRET_KEY = [guid]::NewGuid().ToString()
python backend/init_local.py
python -m pytest backend/tests -q
python backend/benchmark_quality.py
python -m flask --app backend/app_new:create_app run --host 127.0.0.1 --port 5001
```

另开终端运行前端。

```powershell
Set-Location frontend
npm ci
npm run build
npm run preview -- --host 127.0.0.1 --port 5173
```

打开 http://127.0.0.1:5173/authenticity 。先把 img/0.jpg 同时用作两面，再把反面换为 img/1.jpg。前者应提示重复并拒绝推理，后者应显示两面的拍摄质量。在没有真伪模型时，风险等级显示“未评级”。

## 2026 年 12 月 20 日验证记录

- 当前 data/metadata.csv 共 7,559 行。跳过 3 行缺名记录，按 pcgs_id 保留首条有效记录，跳过 3 行重复编号，生成 7,553 条可检索元数据。未导入对应照片。检索记录数不能用作模型样本数。
- 后端 29 项测试通过，含新增 8 项。前端生产构建通过。Edge 实测重复上传返回 HTTP 400，双图上传返回 HTTP 200，未加载真伪模型。检索“袁世凯”可返回匹配条目。
- 将两张 3024 × 3024 的原图分别处理为偏暗、过亮、高斯模糊和低分辨率图，8 张处理图均触发对应提醒，两张原图均未触发提醒。预热一次后重复检测原图对 30 次，本机耗时中位数 64.87 毫秒，不含文件读写、解码、传输及模型推理。

质检按长边至多 640 像素等比缩放，在中心区域计算灰度均值和拉普拉斯方差。亮度低于 40 或高于 220、方差低于 30、原图短边不足 224 像素时提示重拍。只有解码后像素完全相同的两图会被作为重复图拦截。重新压缩、旋转或裁切的同面图可能漏检。

上述阈值属于工程经验值。只有两张原图，尚未在不同机型、光照和币种的独立样本上校准，不能据此推断质检准确率、钱币真伪或识别精度提升。
