# app.py
# 运行: uvicorn app:app --reload --host 0.0.0.0 --port 8000

import base64
import hashlib
from datetime import datetime
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from database import get_db, init_db
from models import MemberCreate, MemberUpdate, AdminLogin, FaceCheckinRequest, MemberResponse, CheckinResponse
from face_api import upload_face, search_face, delete_person
from contextlib import asynccontextmanager
import config

# @asynccontextmanager
# async def lifespan(app: FastAPI):
#     # 这里放置原 startup_event 中的代码 例如：加载模型、连接数据库
#     """启动时初始化数据库"""
#     init_db()
#     # print("系统启动完成！")
#     print("Application is starting up...")
    
#     yield  # 应用会在这里运行，处理请求
    
#     # 这里放置原 shutdown_event 中的代码 例如：释放资源、断开数据库连接
#     print("Application is shutting down...")

# app = FastAPI(lifespan=lifespan, title="健身房人脸识别管理系统")
app = FastAPI(title="健身房人脸识别管理系统")

# 允许跨域（前端开发时需要）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup():
    """启动时初始化数据库"""
    init_db()
    print("系统启动完成！")

# ==================== 管理员相关 ====================

@app.post("/api/admin/login")
def admin_login(data: AdminLogin):
    """管理员登录"""
    conn = get_db()
    cursor = conn.cursor()
    
    password_hash = hashlib.sha256(data.password.encode()).hexdigest()
    cursor.execute(
        "SELECT * FROM admins WHERE username=? AND password_hash=?",
        (data.username, password_hash)
    )
    admin = cursor.fetchone()
    conn.close()
    
    if admin:
        return {"success": True, "message": "登录成功", "token": "simple_admin_token"}
    else:
        raise HTTPException(status_code=401, detail="用户名或密码错误")

# ==================== 会员管理 ====================

@app.get("/api/members")
def get_members():
    """获取所有会员列表"""
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM members ORDER BY created_at DESC")
    members = cursor.fetchall()
    conn.close()
    
    return [
        {
            "id": m["id"],
            "name": m["name"],
            "phone": m["phone"],
            "face_url": m["face_url"],
            "membership_expire": m["membership_expire"],
            "created_at": m["created_at"]
        }
        for m in members
    ]

@app.post("/api/members")
async def create_member(
    name: str = Form(...),
    phone: str = Form(...),
    membership_expire: str = Form(None),
    file: UploadFile = File(None)  # 人脸照片文件
):
    """添加会员（含人脸照片上传）"""
    conn = get_db()
    cursor = conn.cursor()
    
    face_id = None
    face_url = None
    
    # 如果上传了照片，先上传到腾讯云人脸库
    if file:
        # 读取图片并转base64
        image_bytes = await file.read()
        image_base64 = base64.b64encode(image_bytes).decode('utf-8')
        
        # 上传到腾讯云人脸库
        result = upload_face(image_base64, phone)
        if result["success"]:
            face_id = result.get("face_id")
        else:
            conn.close()
            raise HTTPException(status_code=400, detail=f"人脸上传失败: {result['error']}")
    
    try:
        cursor.execute(
            "INSERT INTO members (name, phone, face_id, face_url, membership_expire) VALUES (?, ?, ?, ?, ?)",
            (name, phone, face_id, face_url, membership_expire)
        )
        conn.commit()
        member_id = cursor.lastrowid
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=400, detail=f"添加会员失败: {str(e)}")
    
    conn.close()
    return {"success": True, "member_id": member_id, "message": "会员添加成功"}

@app.delete("/api/members/{member_id}")
def delete_member(member_id: int):
    """删除会员"""
    conn = get_db()
    cursor = conn.cursor()
    
    # 先查出会员手机号（person_id），以便删除腾讯云人脸
    cursor.execute("SELECT phone FROM members WHERE id=?", (member_id,))
    member = cursor.fetchone()
    
    if member:
        delete_person(member["phone"])  # 删除腾讯云人脸库记录
        cursor.execute("DELETE FROM members WHERE id=?", (member_id,))
        cursor.execute("DELETE FROM checkins WHERE member_id=?", (member_id,))
        conn.commit()
    
    conn.close()
    return {"success": True, "message": "会员删除成功"}

# ==================== 人脸识别签到 ====================

@app.post("/api/checkin")
def face_checkin(data: FaceCheckinRequest):
    """
    人脸识别签到
    :param FaceCheckinRequest: 前端传来的照片base64编码
    """
    image_base64 = data.image_base64
    # 调用腾讯云人脸搜索
    result = search_face(image_base64)
    
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result.get("error", "人脸识别失败"))
    
    person_id = result["person_id"]  # 这里存的是手机号
    score = result["score"]
    
    # 根据手机号查找会员
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM members WHERE phone=?", (person_id,))
    member = cursor.fetchone()
    
    if not member:
        conn.close()
        raise HTTPException(status_code=404, detail="会员不存在")
    
    # 检查会员是否过期
    if member["membership_expire"]:
        expire_date = datetime.strptime(member["membership_expire"], "%Y-%m-%d")
        if expire_date < datetime.now():
            conn.close()
            raise HTTPException(status_code=400, detail="会员已过期")
    
    # 记录签到
    cursor.execute(
        "INSERT INTO checkins (member_id) VALUES (?)",
        (member["id"],)
    )
    conn.commit()
    
    # 获取签到时间
    cursor.execute("SELECT * FROM checkins WHERE id=?", (cursor.lastrowid,))
    checkin = cursor.fetchone()
    conn.close()
    
    return {
        "success": True,
        "message": f"签到成功！欢迎 {member['name']}",
        "member_name": member["name"],
        "member_phone": member["phone"],
        "score": score,
        "checkin_time": checkin["checkin_time"]
    }

@app.get("/api/checkins")
def get_checkins(member_phone: str = None):
    """获取签到记录"""
    conn = get_db()
    cursor = conn.cursor()
    
    if member_phone:
        cursor.execute(
            """SELECT c.*, m.name as member_name, m.phone as member_phone 
               FROM checkins c JOIN members m ON c.member_id = m.id 
               WHERE m.phone=? ORDER BY c.checkin_time DESC""",
            (member_phone,)
        )
    else:
        cursor.execute(
            """SELECT c.*, m.name as member_name, m.phone as member_phone 
               FROM checkins c JOIN members m ON c.member_id = m.id 
                ORDER BY c.checkin_time DESC"""
        )
    
    checkins = cursor.fetchall()
    conn.close()
    
    result = [
        {
            "id": c["id"],
            "member_id": c["member_id"],
            "member_name": c["member_name"],
            "member_phone": c["member_phone"],
            "checkin_time": c["checkin_time"]
        }
        for c in checkins
    ]
    print(result)
    return result

# ==================== 启动入口 ====================
if __name__ == "__main__":
    import uvicorn
    
    host = "0.0.0.0"
    port = 8000
    
    print(f"🚀 健身房人脸识别管理系统启动中...")
    print(f"📡 后端API地址: http://localhost:{port}")
    print(f"📖 API文档地址: http://localhost:{port}/docs")
    print(f"🏋️  前端签到页面: http://localhost:5173/checkin")
    print(f"👤 管理后台入口: http://localhost:5173/admin/login")
    
    uvicorn.run(
        "app:app",
        host=host,
        port=port,
        reload=True,
        log_level="info",
        log_config=None
    )
