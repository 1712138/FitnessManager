# config.py
# 腾讯云人脸识别API配置
# 需要去腾讯云控制台开通人脸识别服务，获取密钥
# https://console.cloud.tencent.com/cam/capi

TENCENT_SECRET_ID = "AKID6GG3cyA9vVu64rgIgrqnnfXEl5C7oKfz"
TENCENT_SECRET_KEY = "CE4g7KMBpOq9IH5lHbigR0NXWL0Vs7C8"
TENCENT_REGION = "ap-guangzhou"  # 地域
FACE_GROUP_ID = "gym_members"    # 人脸库分组ID

# 管理员配置(简单起见硬编码，生产环境应该存数据库)
ADMIN_USERNAME = "admin"
ADMIN_PASSWORD = "admin123"