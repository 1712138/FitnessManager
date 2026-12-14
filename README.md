# FitnessManager · 健身房人脸签到系统

FitnessManager 是一个面向健身房前台和管理人员的毕业设计项目。会员可通过摄像头进行人脸签到，管理员可在后台查看概览、管理会员和查询签到记录。

## 功能导览

| 入口 | 功能 |
| --- | --- |
| `/checkin` | 通过浏览器摄像头进行人脸签到 |
| `/admin/login` | 管理员登录 |
| `/admin` | 查看管理仪表盘 |
| `/admin/members` | 查看、登记和删除会员 |
| `/admin/checkins` | 查看签到记录 |

前端使用 Vue 3、Vue Router、Vite 和 Axios。后端使用 FastAPI、SQLite 和腾讯云人脸识别。

## 本地运行

### 1. 获取代码

安装 Git、Python 3 和 Node.js。使用已获仓库访问权限的 GitHub 账号克隆项目。

```bash
git clone https://github.com/1712138/FitnessManager.git
cd FitnessManager
```

### 2. 配置并启动后端

在腾讯云开通人脸识别服务并创建人员库。在本地 `backend/config.py` 中填写 `TENCENT_SECRET_ID`、`TENCENT_SECRET_KEY`、`TENCENT_REGION` 和 `FACE_GROUP_ID`，并设置 `ADMIN_USERNAME` 和 `ADMIN_PASSWORD`。避免提交含真实凭据的配置文件，也不要复制或共享他人的 SSH 私钥。

在项目根目录打开一个终端：

```bash
cd backend
python -m venv .venv
```

macOS 或 Linux：

```bash
source .venv/bin/activate
python -m pip install fastapi uvicorn tencentcloud-sdk-python python-multipart
python app.py
```

Windows PowerShell：

```powershell
.\.venv\Scripts\python.exe -m pip install fastapi uvicorn tencentcloud-sdk-python python-multipart
.\.venv\Scripts\python.exe app.py
```

后端启动后可查看 [FastAPI 接口文档](http://localhost:8000/docs)。

### 3. 启动前端

在项目根目录另开一个终端：

```bash
cd frontend
npm ci
npm run dev
```

打开 [会员签到页](http://localhost:5173/checkin) 并允许浏览器使用摄像头。首次演示可先在 [管理后台](http://localhost:5173/admin/login) 登记一位测试会员，再使用摄像头签到并查看记录。测试前请取得参与者同意。

## 代码入口

| 路径 | 内容 |
| --- | --- |
| [backend/app.py](backend/app.py) | FastAPI 应用、管理员登录、会员和签到接口 |
| [frontend/package.json](frontend/package.json) | 前端依赖和开发命令 |
| [frontend/src/router/index.js](frontend/src/router/index.js) | 签到和后台页面路由 |
