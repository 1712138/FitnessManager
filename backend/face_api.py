# face_api.py
# 需要先安装: pip install tencentcloud-sdk-python

import base64
import json
from tencentcloud.common import credential
from tencentcloud.common.exception.tencent_cloud_sdk_exception import TencentCloudSDKException
from tencentcloud.iai.v20200303 import iai_client, models
from config import TENCENT_SECRET_ID, TENCENT_SECRET_KEY, TENCENT_REGION, FACE_GROUP_ID

# 初始化客户端（全局单例）
try:
    cred = credential.Credential(TENCENT_SECRET_ID, TENCENT_SECRET_KEY)
    client = iai_client.IaiClient(cred, TENCENT_REGION)
except Exception as e:
    print(f"腾讯云初始化失败: {e}")
    client = None

def upload_face(image_base64: str, person_id: str) -> dict:
    """
    上传人脸到腾讯云人脸库
    :param image_base64: 图片的base64编码（不含前缀）
    :param person_id: 人员ID（这里用会员手机号作为唯一标识）
    :return: {"success": True, "face_id": "xxx"} 或 {"success": False, "error": "xxx"}
    """
    if not client:
        return {"success": False, "error": "腾讯云客户端未初始化"}
    
    try:
        req = models.CreatePersonRequest()
        req.GroupId = FACE_GROUP_ID
        req.PersonId = person_id
        req.PersonName = person_id
        req.Image = image_base64
        
        resp = client.CreatePerson(req)
        result = json.loads(resp.to_json_string())
        
        return {
            "success": True,
            "face_id": result.get("FaceId", ""),
            "person_id": person_id
        }
    except TencentCloudSDKException as e:
        # 如果人员已存在，尝试添加人脸
        if "PersonId" in str(e) and "already exists" in str(e) or True:
            return add_face_to_existing_person(image_base64, person_id)
        return {"success": False, "error": str(e)}

def add_face_to_existing_person(image_base64: str, person_id: str) -> dict:
    """向已存在的人员添加新的人脸"""
    try:
        req = models.CreateFaceRequest()
        req.PersonId = person_id
        req.Images = [image_base64]
        
        resp = client.CreateFace(req)
        result = json.loads(resp.to_json_string())
        
        return {
            "success": True,
            "face_id": result.get("SucFaceIds", [""])[0] if result.get("SucFaceIds") else "",
            "person_id": person_id
        }
    except TencentCloudSDKException as e:
        return {"success": False, "error": str(e)}

def search_face(image_base64: str) -> dict:
    """
    人脸搜索：上传一张照片，在库中搜索匹配的人脸
    :return: {"success": True, "person_id": "xxx", "score": 99.5} 或 {"success": False}
    """
    if not client:
        return {"success": False, "error": "腾讯云客户端未初始化"}
    
    try:
        req = models.SearchFacesRequest()
        req.GroupIds = [FACE_GROUP_ID]
        req.Image = image_base64
        req.MaxPersonNum = 1  # 只返回最匹配的1个人
        req.FaceMatchThreshold = 70  # 匹配阈值，高于此分数才返回
        
        resp = client.SearchFaces(req)
        result = json.loads(resp.to_json_string())
        
        if result.get("Results") and len(result["Results"]) > 0:
            candidates = result["Results"][0].get("Candidates", [])
            if candidates:
                return {
                    "success": True,
                    "person_id": candidates[0].get("PersonId", ""),
                    "score": candidates[0].get("Score", 0)
                }
        
        return {"success": False, "error": "未识别到匹配的人脸"}
    except TencentCloudSDKException as e:
        return {"success": False, "error": str(e)}

def delete_person(person_id: str) -> dict:
    """删除人员（删除会员时同步调用）"""
    try:
        req = models.DeletePersonRequest()
        req.PersonId = person_id
        client.DeletePerson(req)
        return {"success": True}
    except Exception as e:
        return {"success": False, "error": str(e)}