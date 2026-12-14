# FitnessManager · 健身房人脸签到与器械导览

简体中文 · [English](README.en.md)

FitnessManager 是一个面向健身房前台、会员和管理员的毕业设计项目。会员可以通过摄像头签到，查看场馆平面图和器械使用指南。管理员可以管理会员、查看签到记录和仪表盘，并维护器械使用状态。

前端使用 Vue 3、Vite 和 MediaPipe，后端使用 FastAPI、SQLite 和腾讯云人脸识别。项目支持 macOS 和 Windows。

## 配置与启动

1. 安装 Python 3.10+ 和 Node.js 18+。前端推荐使用 Node.js 24 LTS。
2. 在腾讯云开通人脸识别服务并创建人员库。
3. 将 [`backend/.env.example`](backend/.env.example) 复制为 `backend/.env`，填写 `TENCENT_SECRET_ID`、`TENCENT_SECRET_KEY` 和 `FACE_GROUP_ID`，并设置新的 `ADMIN_PASSWORD`。服务启动时会据此创建或更新管理员密码。请将真实凭据留在本地 `.env`。
4. 在包含 `start.py` 的项目根目录运行启动脚本。

   **macOS**

   ```bash
   python3 start.py
   ```

   **Windows PowerShell**

   ```powershell
   python .\start.py
   ```

   如果已安装 Windows Python Launcher，也可使用 `py .\start.py`。加上 `--no-browser` 可跳过打开浏览器。

启动脚本会启动前后端并打开签到页。保持终端运行，按 `Ctrl+C` 可停止此脚本启动的服务。后端使用 `backend/.venv`，脚本可以在 macOS 的 Python 3.9 下启动，再为后端选择 Python 3.10 或更高版本。

| 入口 | 用途 |
| --- | --- |
| [会员签到](http://localhost:5173/checkin) | 使用摄像头完成人脸签到 |
| [管理后台](http://localhost:5173/admin/login) | 登记会员、查询记录、管理器械状态 |
| [API 文档](http://localhost:8000/docs) | 查看和调试 FastAPI 接口 |

如需分别启动服务，可在两个终端中运行 [`scripts/`](scripts/) 下对应系统的后端和前端脚本。macOS 可直接运行 `./scripts/start-backend-macos.sh` 和 `./scripts/start-frontend-macos.sh`。Windows 可通过 `powershell -NoProfile -ExecutionPolicy Bypass -File` 分别运行 `scripts/start-backend-windows.ps1` 和 `scripts/start-frontend-windows.ps1`。

## 签到与器械导览

- **签到**：在 localhost 或 HTTPS 页面授予相机权限后，浏览器通过 MediaPipe BlazeFace 检测人脸。仅当单张人脸大小合适且连续四帧保持稳定时，才发送一帧至腾讯云进行识别。同一会员两分钟内重复签到时，后端会复用原记录。
- **会员主页**：签到成功后进入 `/member`，可查看训练天数、连续训练记录、场馆平面图和每周 1–6 天的训练安排。页面空闲 3 分钟或打开满 15 分钟后退出会员会话。
- **场馆与器械**：可从平面图进入区域或器械指南。12 个区域的初始人数和 36 类器械的初始库存、占用均为演示数据。管理员可更新器械状态，也可通过 `PUT /api/zones/{slug}` 更新区域人数。区域接口以 `demo` 或 `staff` 标识数据来源。
- **可选活体检测**：开通腾讯云相应服务后，可在 `backend/.env` 设置 `FACE_LIVENESS_ENABLED=true` 和 `FACE_LIVENESS_MIN_SCORE=40`，再重启后端。该检查默认关闭。启用后，后端会在写入签到前检查同一张采集图片，低分或接口调用失败会阻止签到。

## 本地验证

以下测试可以在本地运行，无需调用腾讯云。

```bash
cd backend
.venv/bin/python -m unittest discover -s tests -v
cd ../frontend
npm ci
npm run build
npm test
```

Windows 后端测试请使用 `backend` 目录中的 `.\.venv\Scripts\python.exe -m unittest discover -s tests -v`。

如果构建复制 `vision_wasm_internal.js` 时出现 `ENOENT`，请确认 `npm ci` 已成功完成，再重新构建。即使前端单元测试通过，也需要运行构建来验证 MediaPipe WASM 文件能否成功复制。

更多验证步骤见 [签到验证记录](docs/checkin-validation.md)。

项目的 [`backend/`](backend/) 包含接口、数据库和云端识别逻辑，[`frontend/`](frontend/) 包含页面和器械素材，[`scripts/`](scripts/) 包含分开启动所需的脚本。
