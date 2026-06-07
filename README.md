# 工具环境准备
## 1. 克隆准备工作
### 1.1 在 C:\Users\Administrator 下创建 .ssh 目录，再创建 config 文件，内容如下：
```
Host github.com  
    HostName github.com  
    User git  
    IdentityFile ~/.ssh/id_1712138  
    IdentitiesOnly yes  
    # 如果要走代理，需取消下面的注释，并换成 git 安装位置和代理端口  
    # ProxyCommand E:\Git\mingw64\bin\connect -S 127.0.0.1:7897 %h %p  
```
### 1.2 将 backend 下的密钥文件 id_1712138 复制到位置 C:\Users\Administrator\\.ssh

### 1.3 克隆代码
```
git clone git@github.com:1712138/FitnessManager.git
```

## 2. 如果没有安装 python 
### 2.1 先下载安装 python install manager 安装管理器
https://www.python.org/ftp/python/pymanager/python-manager-26.2.msix
### 2.2 安装好管理器后，就可以安装 python 3 版本
```
py install 3
```

# 运行步骤
## 1. 后端启动，安装依赖包
```
cd backend  
pip install fastapi uvicorn tencentcloud-sdk-python python-multipart
```
### 1.1 修改 config.py 填入腾讯云密钥 申请地址：
https://console.cloud.tencent.com/aiface

登录腾讯云控制台，开通“人脸识别”服务
获取 SecretId 和 SecretKey
创建人员库，将 GroupId 填到 config.py 中

### 1.2 运行后端
```
python app.py
```
### 1.3 访问后端API文档
http://localhost:8000/docs

## 2. 前端启动
### 2.1 安装NodeJS版本管理器 nvm 在这里下载 
https://www.nvmnode.com/guide/download.html
### 2.2 查看可安装的 nodejs 版本
```
nvm list available
```
### 2.3 安装指定版本的 nodejs，比如安装最新版本
```
nvm install 26.2.0
```
### 2.4 安装前端依赖
```
cd frontend  
npm install  
npm install axios  
```
### 2.5 运行前端
```
npm run dev
```
### 2.6 浏览器访问前端 
http://localhost:5173
### 2.7 前端在 VSCode 调试
#### 2.7.1 在 VSCode 扩展商店搜索 "Vite"，安装下面这个最常用的官方插件  
插件名称：Vite  
作者：antfu (Anthony Fu，Vue/Vite 核心团队成员)  
插件ID：antfu.vite  
图标：黄色闪电 ⚡ 标志  
#### 2.7.2 创建 .vscode/launch.json（Vite 专用版）
```
{
  "version": "0.2.0",
  "configurations": [
    {
      "type": "chrome",
      "request": "launch",
      "name": "🔥 调试 Vue + Vite",
      "url": "http://localhost:5173",
      "webRoot": "${workspaceFolder}/frontend",
      "sourceMapPathOverrides": {
        "/@fs/*": "${workspaceFolder}/frontend/*"
      },
      "preLaunchTask": "npm: dev"
    }
  ]
}
```
#### 2.7.3 创建自动启动任务 .vscode/tasks.json
```
{
  "version": "2.0.0",
  "tasks": [
    {
      "label": "npm: dev",
      "type": "npm",
      "script": "dev",
      "path": "frontend/",
      "isBackground": true,
      "problemMatcher": {
        "owner": "custom",
        "pattern": {
          "regexp": "^$"
        },
        "background": {
          "activeOnStart": true,
          "beginsPattern": "VITE.*ready",
          "endsPattern": "Local:"
        }
      }
    }
  ]
}
```

# 未来展望：可在此基础上，扩展功能：
改进前端UI：引入 Element Plus 组件库
添加更多功能：活体检测、数据统计图表、会员卡种管理
完善错误处理：图片质量校验、重复签到拦截

