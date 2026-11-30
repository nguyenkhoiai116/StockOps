"""Chạy: python -m unittest tests.test_tasks   (việc chờ duyệt / chờ xử lý theo role, dùng database tạm)"""
import os
import secrets
import shutil
import tempfile
import unittest

from wms import create_app
from wms import db as dbm
from wms.db import lock
from wms.features.tasks import TASKS
from wms.roles import can
from wms.users import set_password

PW = secrets.token_urlsafe(12)   # mật khẩu thử, sinh ngẫu nhiên mỗi lần chạy
USERS = {"admin": "admin", "nhap01": "inbound", "luu01": "storage", "soan01": "picking", "xuat01": "shipping"}
PERM = {k: p for k, p, *_ in TASKS}


class TestTasks(unittest.TestCase):
    def setUp(self):
        self.old, self.tmp = dbm.DB, tempfile.mkdtemp()
        dbm.DB = os.path.join(self.tmp, "test.db")
        self.app = create_app()
        for u in USERS:
            self.sql(lambda con, u=u: set_password(con, u, PW))

    def tearDown(self):
        dbm.DB = self.old
        shutil.rmtree(self.tmp)

    def sql(self, fn):
        con = dbm.db()
        with con:
            lock(con)
            fn(con)
        con.close()

    def keys(self, user):
        c = self.app.test_client()
        self.assertEqual(c.post("/api/login", json={"user": user, "pass": PW}).status_code, 200)
        r = c.get("/api/tasks")
        self.assertEqual(r.status_code, 200)
        return {t["key"]: t for t in r.get_json()["items"]}

    def test_need_login(self):
        self.assertEqual(self.app.test_client().get("/api/tasks").status_code, 401)

    def test_only_own_perm(self):
        """Mỗi role chỉ nhận việc mà chính role đó có quyền bấm."""
        for u, role in USERS.items():
            for k, t in self.keys(u).items():
                self.assertGreater(t["n"], 0)
                if k != "kvis":
                    self.assertTrue(can(role, PERM[k]), f"{u} không được thấy {k}")

    def test_new_order_goes_to_picking(self):
        self.sql(lambda con: con.execute("UPDATE sos SET status='new' WHERE id=(SELECT MIN(id) FROM sos)"))
        self.assertIn("so_new", self.keys("soan01"))
        self.assertIn("so_new", self.keys("admin"))
        self.assertNotIn("so_new", self.keys("luu01"))
        self.assertNotIn("so_new", self.keys("xuat01"))

    def test_putaway_goes_to_storage(self):
        self.sql(lambda con: con.execute("UPDATE batches SET zone=NULL WHERE id=(SELECT MIN(id) FROM batches WHERE qty>0)"))
        t = self.keys("luu01")["putaway"]
        self.assertEqual(t["page"], "inv")
        self.assertNotIn("putaway", self.keys("soan01"))

    def test_approve_only_admin(self):
        """Phiếu yêu cầu đặt hàng chờ duyệt: chỉ Quản lý kho (admin) được báo."""
        self.sql(lambda con: con.execute("""INSERT INTO purchase_requests(req_no, needed_date, created_by, created_name, created_at)
                                             VALUES('YC-TEST', '2026-12-05', 'luu01', 'Lưu kho', '2026-11-30 10:00')"""))
        self.assertTrue(self.keys("admin")["pr_approve"]["approve"])
        self.assertNotIn("pr_approve", self.keys("luu01"))


if __name__ == "__main__":
    unittest.main()
