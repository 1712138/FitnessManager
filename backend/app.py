# app.py
# 运行: uvicorn app:app --reload --host 0.0.0.0 --port 8000

import base64
import hashlib
import secrets
import sqlite3
import time
from datetime import date, datetime, timedelta
from fastapi import FastAPI, HTTPException, UploadFile, File, Form, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.middleware.cors import CORSMiddleware
from database import get_db, init_db
from models import AdminLogin, FaceCheckinRequest, EquipmentAvailabilityUpdate, ZoneOccupancyUpdate
from face_api import upload_face, search_face, delete_person, detect_live_face
from config import FACE_LIVENESS_ENABLED, FACE_LIVENESS_MIN_SCORE
from equipment_catalog import EQUIPMENT


app = FastAPI(title="Gym Face Check-in Management System")

# 允许跨域（前端开发时需要）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Sessions expire after eight hours; restarting the backend logs administrators out.
_sessions = {}
_bearer = HTTPBearer(auto_error=False)

def require_admin(credentials: HTTPAuthorizationCredentials = Depends(_bearer)):
    now = time.time()
    if not credentials or credentials.scheme.lower() != "bearer":
        raise HTTPException(status_code=401, detail="Please sign in as an administrator")
    expires = _sessions.get(credentials.credentials, 0)
    if expires <= now:
        _sessions.pop(credentials.credentials, None)
        raise HTTPException(status_code=401, detail="Your session has expired. Please sign in again.")

@app.on_event("startup")
def startup():
    """启动时初始化数据库"""
    init_db()
    print("System started.")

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
        token = secrets.token_urlsafe(32)
        _sessions[token] = time.time() + 8 * 60 * 60
        return {"success": True, "message": "Signed in successfully", "token": token}
    else:
        raise HTTPException(status_code=401, detail="Incorrect username or password")

# ==================== 后台概览 ====================

@app.get("/api/admin/stats")
def admin_stats(_: None = Depends(require_admin)):
    """Overview metrics and a seven-day check-in trend in local dates."""
    from datetime import timedelta

    today = date.today()
    dates = [(today - timedelta(days=offset)).isoformat() for offset in range(6, -1, -1)]
    conn = get_db()
    cursor = conn.cursor()
    total_members = cursor.execute("SELECT COUNT(*) FROM members").fetchone()[0]
    face_enrolled = cursor.execute(
        "SELECT COUNT(*) FROM members WHERE face_id IS NOT NULL AND face_id != ''"
    ).fetchone()[0]
    active_members = cursor.execute(
        "SELECT COUNT(*) FROM members WHERE membership_expire IS NULL OR membership_expire >= ?",
        (today.isoformat(),),
    ).fetchone()[0]
    expiring_soon = cursor.execute(
        "SELECT COUNT(*) FROM members WHERE membership_expire BETWEEN ? AND ?",
        (today.isoformat(), (today + timedelta(days=30)).isoformat()),
    ).fetchone()[0]
    rows = cursor.execute(
        "SELECT date(checkin_time, 'localtime') AS day, COUNT(*) AS total "
        "FROM checkins WHERE date(checkin_time, 'localtime') >= ? GROUP BY day",
        (dates[0],),
    ).fetchall()
    conn.close()
    counts = {row["day"]: row["total"] for row in rows}
    trend = [{"date": day, "count": counts.get(day, 0)} for day in dates]
    return {
        "total_members": total_members,
        "face_enrolled": face_enrolled,
        "active_members": active_members,
        "today_checkins": counts.get(today.isoformat(), 0),
        "expiring_soon": expiring_soon,
        "trend": trend,
    }

# ==================== Equipment guide ====================

@app.get("/api/zones")
def get_zones():
    """Area occupancy snapshots; demo values until manually updated."""
    conn = get_db()
    rows = conn.execute("SELECT slug, people, capacity, updated_at FROM zone_status").fetchall()
    conn.close()
    return [
        {"slug": row["slug"], "people": row["people"],
         "capacity": row["capacity"], "updated_at": row["updated_at"],
         "source": "staff" if row["updated_at"] else "demo"}
        for row in rows
    ]

@app.put("/api/zones/{slug}")
def update_zone(slug: str, data: ZoneOccupancyUpdate, _: None = Depends(require_admin)):
    """Staff can replace a demonstration count with a current reading."""
    if data.people > data.capacity:
        raise HTTPException(status_code=400, detail="People cannot exceed zone capacity")
    conn = get_db()
    cursor = conn.execute(
        "UPDATE zone_status SET people=?, capacity=?, updated_at=? WHERE slug=?",
        (data.people, data.capacity, datetime.now().astimezone().isoformat(timespec="seconds"), slug),
    )
    conn.commit()
    found = cursor.rowcount
    conn.close()
    if not found:
        raise HTTPException(status_code=404, detail="Zone not found")
    return {"success": True}

@app.get("/api/equipment")
def get_equipment():
    """Public guide and staff-updated availability. Unconfigured items are not free."""
    conn = get_db()
    rows = conn.execute("SELECT * FROM equipment_status").fetchall()
    conn.close()
    status = {row["slug"]: row for row in rows}
    result = []
    for slug, name, category, muscles, _, steps, safety in EQUIPMENT:
        row = status.get(slug)
        total = row["total_units"] if row else None
        occupied = row["in_use_units"] if row else 0
        result.append({
            "slug": slug, "name": name, "category": category,
            "muscles": muscles, "image": f"/equipment/{slug}.png",
            "tutorial_image": f"/equipment-guides/{slug}.png",
            "steps": steps, "safety": safety,
            "total_units": total, "in_use_units": occupied,
            "available_units": None if total is None else total - occupied,
            "updated_at": row["updated_at"] if row else None,
        })
    return result

@app.put("/api/equipment/{slug}/availability")
def update_equipment_availability(
    slug: str, data: EquipmentAvailabilityUpdate, _: None = Depends(require_admin)
):
    """Staff manually records capacity and current occupancy."""
    if slug not in {item[0] for item in EQUIPMENT}:
        raise HTTPException(status_code=404, detail="Equipment not found")
    if data.in_use_units > data.total_units:
        raise HTTPException(status_code=400, detail="In-use units cannot exceed total units")
    conn = get_db()
    conn.execute(
        "UPDATE equipment_status SET total_units=?, in_use_units=?, updated_at=? WHERE slug=?",
        (data.total_units, data.in_use_units, datetime.now().astimezone().isoformat(timespec="seconds"), slug),
    )
    conn.commit()
    conn.close()
    return {"success": True}

# ==================== 会员管理 ====================

@app.get("/api/members")
def get_members(_: None = Depends(require_admin)):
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
            "has_face": bool(m["face_id"]),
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
    file: UploadFile = File(...),
    _: None = Depends(require_admin)
):
    """添加会员（含人脸照片上传）"""
    name, phone = name.strip(), phone.strip()
    if not name or not phone:
        raise HTTPException(status_code=400, detail="Name and phone number are required")
    if membership_expire:
        try:
            date.fromisoformat(membership_expire)
        except ValueError:
            raise HTTPException(status_code=400, detail="Expiry date must use YYYY-MM-DD format")
    conn = get_db()
    cursor = conn.cursor()
    if cursor.execute("SELECT 1 FROM members WHERE phone=?", (phone,)).fetchone():
        conn.close()
        raise HTTPException(status_code=409, detail="This phone number is already registered")
    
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
            raise HTTPException(status_code=400, detail=f"Face upload failed: {result['error']}")
    
    try:
        cursor.execute(
            "INSERT INTO members (name, phone, face_id, face_url, membership_expire) VALUES (?, ?, ?, ?, ?)",
            (name, phone, face_id, face_url, membership_expire)
        )
        conn.commit()
        member_id = cursor.lastrowid
    except sqlite3.IntegrityError:
        if face_id:
            delete_person(phone)
        conn.close()
        raise HTTPException(status_code=409, detail="This phone number is already registered")
    
    conn.close()
    return {"success": True, "member_id": member_id, "message": "Member added successfully"}

@app.delete("/api/members/{member_id}")
def delete_member(member_id: int, _: None = Depends(require_admin)):
    """删除会员"""
    conn = get_db()
    cursor = conn.cursor()
    
    # 先查出会员手机号（person_id），以便删除腾讯云人脸
    cursor.execute("SELECT phone, face_id FROM members WHERE id=?", (member_id,))
    member = cursor.fetchone()
    
    if member:
        if member["face_id"]:
            result = delete_person(member["phone"])
            if not result["success"]:
                conn.close()
                raise HTTPException(status_code=502, detail="Could not remove the cloud face record. Please try again.")
        cursor.execute("DELETE FROM checkins WHERE member_id=?", (member_id,))
        cursor.execute("DELETE FROM members WHERE id=?", (member_id,))
        conn.commit()
    
    conn.close()
    return {"success": True, "message": "Member deleted successfully"}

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
        raise HTTPException(status_code=400, detail=result.get("error", "Face recognition failed"))
    
    person_id = result["person_id"]  # 这里存的是手机号
    score = result["score"]
    
    # 根据手机号查找会员
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM members WHERE phone=?", (person_id,))
    member = cursor.fetchone()
    
    if not member:
        conn.close()
        raise HTTPException(status_code=404, detail="Member not found")
    
    # 检查会员是否过期
    if member["membership_expire"]:
        expire_date = datetime.strptime(member["membership_expire"], "%Y-%m-%d")
        if expire_date.date() < date.today():
            conn.close()
            raise HTTPException(status_code=400, detail="Membership has expired")

    # Search first so unknown faces do not incur an additional billable call.
    # In enabled mode, never record a check-in when the anti-spoof service fails.
    if FACE_LIVENESS_ENABLED:
        try:
            liveness = detect_live_face(image_base64)
        except Exception:
            conn.close()
            raise HTTPException(status_code=503, detail="Liveness check unavailable. Please ask staff for help.")
        if not liveness["success"]:
            conn.close()
            raise HTTPException(status_code=503, detail="Liveness check unavailable. Please ask staff for help.")
        if liveness["score"] < FACE_LIVENESS_MIN_SCORE:
            conn.close()
            raise HTTPException(status_code=403, detail="Liveness check failed. Please face the camera directly.")
    
    # Automatic scanning can recognize the same member again before the page
    # navigates away. Reuse a recent check-in rather than recording duplicates.
    cursor.execute("BEGIN IMMEDIATE")
    checkin = cursor.execute(
        "SELECT * FROM checkins WHERE member_id=? "
        "AND checkin_time >= datetime('now', '-2 minutes') "
        "ORDER BY id DESC LIMIT 1",
        (member["id"],),
    ).fetchone()
    already_checked_in = checkin is not None
    if not already_checked_in:
        cursor.execute("INSERT INTO checkins (member_id) VALUES (?)", (member["id"],))
        checkin = cursor.execute("SELECT * FROM checkins WHERE id=?", (cursor.lastrowid,)).fetchone()
    conn.commit()

    # Check-in date and distinct workout days for member progress.
    workout_dates = [date.fromisoformat(row[0]) for row in cursor.execute(
        "SELECT DISTINCT date(checkin_time, 'localtime') FROM checkins "
        "WHERE member_id=? ORDER BY 1 DESC", (member["id"],)
    ).fetchall()]
    conn.close()

    streak = 0
    expected = date.today()
    for workout_day in workout_dates:
        if workout_day == expected:
            streak += 1
            expected -= timedelta(days=1)
        elif workout_day < expected:
            break
    quotes = (
        "Every workout is a step toward a stronger you.",
        "Progress is built one consistent day at a time.",
        "Show up for yourself today. Your future self will thank you.",
        "Strength grows when you keep going.",
        "A small effort today can become a powerful habit.",
        "You do not have to be perfect. You only have to keep moving.",
        "The best workout is the one you completed today.",
    )
    
    return {
        "success": True,
        "message": f"Check-in successful. Welcome, {member['name']}",
        "member_name": member["name"],
        "member_phone": member["phone"],
        "score": score,
        "liveness_checked": FACE_LIVENESS_ENABLED,
        "checkin_time": checkin["checkin_time"],
        "already_checked_in": already_checked_in,
        "workout_days": len(workout_dates),
        "current_streak": streak,
        "daily_quote": quotes[date.today().toordinal() % len(quotes)],
    }

@app.get("/api/checkins")
def get_checkins(member_phone: str = None, _: None = Depends(require_admin)):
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
    return result

# ==================== 启动入口 ====================
if __name__ == "__main__":
    import uvicorn
    
    host = "0.0.0.0"
    port = 8000
    
    print(f"🚀 Gym Face Check-in Management Systemstarting...")
    print(f"📡 Backend API: http://localhost:{port}")
    print(f"📖 API documentation: http://localhost:{port}/docs")
    print(f"🏋️  Face check-in page: http://localhost:5173/checkin")
    print(f"👤 Admin portal: http://localhost:5173/admin/login")
    
    uvicorn.run(
        "app:app",
        host=host,
        port=port,
        reload=True,
        log_level="info",
        log_config=None
    )
