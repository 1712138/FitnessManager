# app.py
# Run: uvicorn app:app --reload --host 0.0.0.0 --port 8000

import base64
import hashlib
from datetime import datetime
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware
from database import get_db, init_db
from models import MemberCreate, MemberUpdate, AdminLogin, FaceCheckinRequest, MemberResponse, CheckinResponse
from face_api import upload_face, search_face, delete_person
import config

app = FastAPI(title="Gym Face Recognition Management System")

# Allow CORS (required for frontend development)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def startup():
    """Initialize the database at startup"""
    init_db()
    print("System startup complete!")

# ==================== Admin Related ====================

@app.post("/api/admin/login")
def admin_login(data: AdminLogin):
    """Admin login"""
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
        return {"success": True, "message": "Login successful", "token": "simple_admin_token"}
    else:
        raise HTTPException(status_code=401, detail="Invalid username or password")

# ==================== Member Management ====================

@app.get("/api/members")
def get_members():
    """Get all members list"""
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
    file: UploadFile = File(None)  # Face photo file
):
    """Add member (with face photo upload)"""
    conn = get_db()
    cursor = conn.cursor()
    
    face_id = None
    face_url = None
    
    # If a photo is uploaded, upload it to Tencent Cloud Face Library first
    if file:
        # Read image and convert to base64
        image_bytes = await file.read()
        image_base64 = base64.b64encode(image_bytes).decode('utf-8')
        
        # Upload to Tencent Cloud Face Library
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
    except Exception as e:
        conn.close()
        raise HTTPException(status_code=400, detail=f"Failed to add member: {str(e)}")
    
    conn.close()
    return {"success": True, "member_id": member_id, "message": "Member added successfully"}

@app.delete("/api/members/{member_id}")
def delete_member(member_id: int):
    """Delete member"""
    conn = get_db()
    cursor = conn.cursor()
    
    # First retrieve the member's phone number (person_id) to delete the face from Tencent Cloud
    cursor.execute("SELECT phone FROM members WHERE id=?", (member_id,))
    member = cursor.fetchone()
    
    if member:
        delete_person(member["phone"])  # Delete face record from Tencent Cloud Face Library
        cursor.execute("DELETE FROM members WHERE id=?", (member_id,))
        cursor.execute("DELETE FROM checkins WHERE member_id=?", (member_id,))
        conn.commit()
    
    conn.close()
    return {"success": True, "message": "Member deleted successfully"}

# ==================== Face Recognition Check-in ====================

@app.post("/api/checkin")
def face_checkin(data: FaceCheckinRequest):
    """
    Face recognition check-in
    :param FaceCheckinRequest: Base64 encoded photo from the frontend
    """
    image_base64 = data.image_base64
    # Call Tencent Cloud face search
    result = search_face(image_base64)
    
    if not result["success"]:
        raise HTTPException(status_code=400, detail=result.get("error", "Face recognition failed"))
    
    person_id = result["person_id"]  # This stores the phone number
    score = result["score"]
    
    # Find member by phone number
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM members WHERE phone=?", (person_id,))
    member = cursor.fetchone()
    
    if not member:
        conn.close()
        raise HTTPException(status_code=404, detail="Member not found")
    
    # Check if membership has expired
    if member["membership_expire"]:
        expire_date = datetime.strptime(member["membership_expire"], "%Y-%m-%d")
        if expire_date < datetime.now():
            conn.close()
            raise HTTPException(status_code=400, detail="Membership has expired")
    
    # Record check-in
    cursor.execute(
        "INSERT INTO checkins (member_id) VALUES (?)",
        (member["id"],)
    )
    conn.commit()
    
    # Get check-in time
    cursor.execute("SELECT * FROM checkins WHERE id=?", (cursor.lastrowid,))
    checkin = cursor.fetchone()
    conn.close()
    
    return {
        "success": True,
        "message": f"Check-in successful! Welcome {member['name']}",
        "member_name": member["name"],
        "member_phone": member["phone"],
        "score": score,
        "checkin_time": checkin["checkin_time"]
    }

@app.get("/api/checkins")
def get_checkins(member_phone: str = None):
    """Get check-in records"""
    conn = get_db()
    cursor = conn.cursor()
    
    if member_phone:
        cursor.execute(
            """SELECT c.*, m.name as member_name, m.phone as member_phone 
               FROM checkins c JOIN members m ON c.member_id = m.id 
               WHERE c.member_phone=? ORDER BY c.checkin_time DESC""",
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

# ==================== Entry Point ====================
if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
