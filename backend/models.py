# models.py
from pydantic import BaseModel, Field
from typing import Optional
from datetime import date, datetime

# 请求模型
class MemberCreate(BaseModel):
    name: str
    phone: str
    membership_expire: Optional[str] = None  # 日期字符串 "2025-12-31"

class MemberUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    membership_expire: Optional[str] = None

class AdminLogin(BaseModel):
    username: str
    password: str

class FaceCheckinRequest(BaseModel):
    image_base64: str  # 前端传来的照片base64编码

# 响应模型
class MemberResponse(BaseModel):
    id: int
    name: str
    phone: str
    face_url: Optional[str] = None
    membership_expire: Optional[str] = None
    created_at: Optional[str] = None

class CheckinResponse(BaseModel):
    id: int
    member_name: str
    member_phone: str
    checkin_time: str
class EquipmentAvailabilityUpdate(BaseModel):
    total_units: int = Field(ge=0)
    in_use_units: int = Field(ge=0)

class ZoneOccupancyUpdate(BaseModel):
    people: int = Field(ge=0)
    capacity: int = Field(gt=0)
