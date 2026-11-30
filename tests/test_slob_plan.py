"""Chạy: python -m unittest tests.test_slob_plan   (database tạm, không gọi AI thật)

Xử lý lô cận date / hết hạn / lỗi: gợi ý theo bậc, lô lỗi vào danh sách, AI gợi ý, hủy xong biến mất khỏi sơ đồ.
"""
import os
import secrets
import shutil
import tempfile
import unittest
from unittest import mock

from wms import create_app
from wms import db as dbm
from wms.ai import llm
from wms.storage_ai import rule_plan
from wms.users import set_password

PW = secrets.token_urlsafe(12)


class TestRulePlan(unittest.TestCase):
    def test_bac_giam_gia(self):
        self.assertEqual(rule_plan(100, 80, False, 1000)["discount_pct"], 0)
        self.assertEqual(rule_plan(40, 30, False, 1000)["discount_pct"], 15)
        self.assertEqual(rule_plan(20, 15, False, 1000)["discount_pct"], 30)
        self.assertEqual(rule_plan(3, 5, False, 1000)["discount_pct"], 50)
        self.assertEqual(rule_plan(3, 5, False, 1000)["recovery"], 500)

    def test_khong_kip_ban_thi_tang_bac(self):
        self.assertEqual(rule_plan(40, 30, False, 1000, sellout=60)["discount_pct"], 30)

    def test_het_han_hoac_loi_thi_huy(self):
        self.assertEqual(rule_plan(-2, 0, False, 1000)["action_type"], "dispose")
        self.assertEqual(rule_plan(90, 80, True, 1000)["action_type"], "dispose")


class TestSlobFlow(unittest.TestCase):
    def setUp(self):
        self.old, self.tmp = dbm.DB, tempfile.mkdtemp()
        dbm.DB = os.path.join(self.tmp, "test.db")
        self.app = create_app()
        con = dbm.db()
        with con:
            for u in ("admin", "luu01"):
                set_password(con, u, PW)
            con.execute("INSERT INTO products (sku,name,storage,price,shelf) VALUES ('SKU-L','Hàng lỗi thử','dry',10000,180)")
            pid = con.execute("SELECT id FROM products WHERE sku='SKU-L'").fetchone()[0]
            z = con.execute("SELECT code FROM zones WHERE storage='dry' LIMIT 1").fetchone()[0]
            used = {r[0] for r in con.execute("SELECT bin FROM batches WHERE zone=? AND qty>0", (z,))}
            bn = next(i for i in range(1, 999) if i not in used)
            # lô lỗi còn hạn dài, đã cách ly; lô cận date 20 ngày (11% vòng đời)
            self.bid = con.execute("INSERT INTO batches (product_id,batch_no,exp,qty,zone,bin,q_status) VALUES (?,?,?,?,?,?,'quarantine')",
                                   (pid, "LOI-01", dbm.day(150), 4, z, bn)).lastrowid
            used.add(bn)
            bn2 = next(i for i in range(1, 999) if i not in used)
            self.near = con.execute("INSERT INTO batches (product_id,batch_no,exp,qty,zone,bin) VALUES (?,?,?,?,?,?)",
                                    (pid, "CAN-01", dbm.day(20), 6, z, bn2)).lastrowid
        con.close()

    def tearDown(self):
        dbm.DB = self.old
        shutil.rmtree(self.tmp)

    def login(self, u):
        c = self.app.test_client()
        c.post("/api/login", json={"user": u, "pass": PW})
        return c

    def lots_on_map(self, c):
        d = c.get("/api/layout").get_json()
        return {it["batch_no"] for z in d["zones"] for it in z["items"]}

    def test_lo_loi_vao_danh_sach_va_huy_xong_bien_mat(self):
        luu, adm = self.login("luu01"), self.login("admin")
        risks = luu.get("/api/storage/intel").get_json()["slob"]["expiry_risks"]
        e = next(x for x in risks if x["batch_id"] == self.bid)
        self.assertTrue(e["defect"])
        self.assertEqual(e["plan"]["action_type"], "dispose")
        self.assertIn("LOI-01", self.lots_on_map(adm))

        r = luu.post("/api/storage/slob-decisions", json={"action_type": "dispose", "batch_id": self.bid, "qty": 4,
                                                          "cause_tags": "Lỗi sản xuất / Biến chất bảo quản", "reason": "Lô lỗi"})
        self.assertEqual(r.status_code, 200, r.get_json())
        did = r.get_json()["id"]
        risks = luu.get("/api/storage/intel").get_json()["slob"]["expiry_risks"]
        self.assertTrue(next(x for x in risks if x["batch_id"] == self.bid)["pending_disp"])
        self.assertIn("LOI-01", self.lots_on_map(adm))   # chờ duyệt: hàng vẫn nằm trên kệ

        r = adm.post(f"/api/storage/slob-decisions/{did}/approve", json={"action": "approve"})
        self.assertEqual(r.status_code, 200, r.get_json())
        self.assertNotIn("LOI-01", self.lots_on_map(adm))
        risks = luu.get("/api/storage/intel").get_json()["slob"]["expiry_risks"]
        self.assertFalse(any(x["batch_id"] == self.bid for x in risks))

    def test_ai_goi_y_va_du_phong(self):
        luu = self.login("luu01")
        fake = {"text": '{"action_type":"promo_push","discount_pct":35,"channel":"Combo","method":"Ghép combo",'
                        '"reason":"Còn 20 ngày","recovery":39000}', "calls": [], "model": "m-test", "usage": {}}
        with mock.patch.object(llm, "chat", return_value=fake) as ch:
            d = luu.get(f"/api/storage/slob-suggest/{self.near}").get_json()
        self.assertEqual((d["source"], d["discount_pct"], d["model"]), ("ai", 35, "m-test"))
        self.assertEqual(ch.call_args.kwargs["model"], llm.cfg()["slob_model"])

        # AI đòi hủy lô còn hạn -> không nhận, dùng luật
        bad = dict(fake, text='{"action_type":"dispose"}')
        with mock.patch.object(llm, "chat", return_value=bad):
            d = luu.get(f"/api/storage/slob-suggest/{self.near}").get_json()
        self.assertEqual((d["source"], d["action_type"]), ("rule", "promo_push"))

        # AI lỗi -> luật
        with mock.patch.object(llm, "chat", side_effect=llm.LLMError("x")):
            d = luu.get(f"/api/storage/slob-suggest/{self.near}").get_json()
        self.assertEqual(d["source"], "rule")

        # lô lỗi: không hỏi AI, luôn hủy
        with mock.patch.object(llm, "chat") as ch:
            d = luu.get(f"/api/storage/slob-suggest/{self.bid}").get_json()
        ch.assert_not_called()
        self.assertEqual(d["action_type"], "dispose")
        self.assertEqual(luu.get("/api/storage/slob-suggest/999999").status_code, 404)


if __name__ == "__main__":
    unittest.main()
