"""Check that optional anti-spoofing never allows an unverified check-in."""
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import app as app_module
from models import FaceCheckinRequest
from fastapi import HTTPException


class CheckinLivenessTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory()
        self.db_path = Path(self.temporary.name) / "gym.db"
        with self.connection() as conn:
            conn.executescript("""
                CREATE TABLE members (
                    id INTEGER PRIMARY KEY, name TEXT, phone TEXT,
                    membership_expire TEXT
                );
                CREATE TABLE checkins (
                    id INTEGER PRIMARY KEY, member_id INTEGER,
                    checkin_time DATETIME DEFAULT CURRENT_TIMESTAMP
                );
                INSERT INTO members VALUES (1, 'Demo Member', '123456', NULL);
            """)
        self.db_patch = patch.object(app_module, "get_db", self.connection)
        self.search_patch = patch.object(app_module, "search_face", return_value={
            "success": True, "person_id": "123456", "score": 95
        })
        self.flag_patch = patch.object(app_module, "FACE_LIVENESS_ENABLED", True)
        for entry in (self.db_patch, self.search_patch, self.flag_patch):
            entry.start()

    def tearDown(self):
        for entry in (self.flag_patch, self.search_patch, self.db_patch):
            entry.stop()
        self.temporary.cleanup()

    def connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def count_checkins(self):
        with self.connection() as conn:
            return conn.execute("SELECT COUNT(*) FROM checkins").fetchone()[0]

    def test_verified_live_face_is_recorded_once(self):
        with patch.object(app_module, "detect_live_face", return_value={"success": True, "score": 91}) as check:
            first = app_module.face_checkin(FaceCheckinRequest(image_base64="image"))
            second = app_module.face_checkin(FaceCheckinRequest(image_base64="image"))
        self.assertTrue(first["liveness_checked"])
        self.assertFalse(first["already_checked_in"])
        self.assertTrue(second["already_checked_in"])
        self.assertEqual(self.count_checkins(), 1)
        self.assertEqual(check.call_count, 2)

    def test_low_score_cannot_create_checkin(self):
        with patch.object(app_module, "detect_live_face", return_value={"success": True, "score": 12}):
            with self.assertRaises(HTTPException) as raised:
                app_module.face_checkin(FaceCheckinRequest(image_base64="image"))
        self.assertEqual(raised.exception.status_code, 403)
        self.assertEqual(self.count_checkins(), 0)

    def test_cloud_failure_cannot_create_checkin(self):
        with patch.object(app_module, "detect_live_face", return_value={"success": False, "error": "quota"}):
            with self.assertRaises(HTTPException) as raised:
                app_module.face_checkin(FaceCheckinRequest(image_base64="image"))
        self.assertEqual(raised.exception.status_code, 503)
        self.assertEqual(self.count_checkins(), 0)

    def test_unexpected_cloud_exception_also_fails_closed(self):
        with patch.object(app_module, "detect_live_face", side_effect=RuntimeError("network")):
            with self.assertRaises(HTTPException) as raised:
                app_module.face_checkin(FaceCheckinRequest(image_base64="image"))
        self.assertEqual(raised.exception.status_code, 503)
        self.assertEqual(self.count_checkins(), 0)

    def test_disabled_mode_keeps_existing_checkin_flow(self):
        with patch.object(app_module, "FACE_LIVENESS_ENABLED", False), \
             patch.object(app_module, "detect_live_face") as check:
            result = app_module.face_checkin(FaceCheckinRequest(image_base64="image"))
        check.assert_not_called()
        self.assertFalse(result["liveness_checked"])
        self.assertEqual(self.count_checkins(), 1)

    def test_unknown_member_does_not_call_billable_liveness(self):
        with patch.object(app_module, "search_face", return_value={"success": False, "error": "No matching face recognized"}), \
             patch.object(app_module, "detect_live_face") as check:
            with self.assertRaises(HTTPException):
                app_module.face_checkin(FaceCheckinRequest(image_base64="image"))
        check.assert_not_called()
        self.assertEqual(self.count_checkins(), 0)


if __name__ == "__main__":
    unittest.main()
