# 工具环境准备
## 如果没有安装 python 
### 下载安装 python install manager
https://www.python.org/ftp/python/pymanager/python-manager-26.2.msix
### 安装好管理器后，就可以安装 python
py install 3
 

# 运行步骤
## 1. 后端启动
cd backend
pip install fastapi uvicorn tencentcloud-sdk-python python-multipart
# 修改 config.py 填入腾讯云密钥 https://console.cloud.tencent.com/aiface
python app.py
# 访问 http://localhost:8000/docs 可以看到API文档

## 2. 前端启动
### 安装 nvm https://www.nvmnode.com/guide/download.html
cd frontend
npm install
npm install axios
npm run dev
# 访问 http://localhost:5173

## 3. 腾讯云人脸识别配置
登录腾讯云控制台，开通“人脸识别”服务
获取 SecretId 和 SecretKey
创建人员库，将 GroupId 填到 config.py 中

## 可运行的基础框架，在此基础上：
改进前端UI：引入 Element Plus 组件库
添加更多功能：活体检测、数据统计图表、会员卡种管理
完善错误处理：图片质量校验、重复签到拦截

# 关于上传代码
## git config --global credential.helper manager-core

