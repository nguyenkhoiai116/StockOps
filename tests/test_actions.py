"""Chạy: python -m unittest tests.test_actions   (thẻ đề xuất của Kvis: propose_* -> Xác nhận / Từ chối)

Kvis chỉ ghi agent_actions. Nghiệp vụ thật (phiếu yêu cầu đặt hàng, điều chỉnh tồn) chỉ chạy khi người có quyền bấm Xác nhận.
"""
import json
import threading
import unittest

from tests.test_workflows import Base
from wms import db as dbm
from wms.ai import tools


class ActionsTest(Base):
    def user(self, name):
        r = self.con.execute("SELECT id, role, name FROM users WHERE username=?", (name,)).fetchone()
        return {"id": r["id"], "role": r["role"], "name": r["name"]}

    def propose(self, name, tool, args):
        return tools.call(self.con, self.user(name), tool, json.dumps(args))

    def prs(self):
        return self.con.execute("SELECT COUNT(*) FROM purchase_requests").fetchone()[0]

    def test_de_xuat_khong_tu_chay_nghiep_vu(self):
        r = self.propose("luu01", "propose_purchase_request", {"sku": "SKU-WD", "qty": 40, "reason": "dưới tồn an toàn"})
        self.assertIn("action_id", r, r)
        self.assertEqual(self.prs(), 0)   # chỉ có thẻ, chưa có phiếu
        a = self.con.execute("SELECT kind, status FROM agent_actions WHERE id=?", (r["action_id"],)).fetchone()
        self.assertEqual((a["kind"], a["status"]), ("pr", "proposed"))

    def test_trung_de_xuat_tra_lai_the_cu(self):
        a = self.propose("luu01", "propose_purchase_request", {"sku": "SKU-WD", "qty": 40, "reason": "x"})
        b = self.propose("luu01", "propose_purchase_request", {"sku": "SKU-WD", "qty": 40, "reason": "y"})
        self.assertEqual(a["action_id"], b["action_id"])

    def test_xac_nhan_tao_phieu_yeu_cau(self):
        aid = self.propose("luu01", "propose_purchase_request", {"sku": "SKU-WD", "qty": 40, "reason": "x"})["action_id"]
        c = self.login("luu01")
        self.assertEqual(c.get("/api/agent/actions").get_json()["items"][0]["id"], aid)
        r = c.post(f"/api/agent/actions/{aid}/confirm")
        self.assertEqual(r.status_code, 200, r.get_json())
        self.assertIn("YCMH", r.get_json()["result"])
        self.assertEqual(self.prs(), 1)
        self.assertEqual(c.post(f"/api/agent/actions/{aid}/confirm").status_code, 400)   # lần 2 bị chặn
        self.assertEqual(self.prs(), 1)
        self.assertEqual(c.get("/api/agent/actions").get_json()["items"], [])

    def test_tu_choi(self):
        aid = self.propose("luu01", "propose_purchase_request", {"sku": "SKU-WD", "qty": 40, "reason": "x"})["action_id"]
        c = self.login("luu01")
        self.assertEqual(c.post(f"/api/agent/actions/{aid}/reject").status_code, 200)
        self.assertEqual(c.post(f"/api/agent/actions/{aid}/confirm").status_code, 400)
        self.assertEqual(self.prs(), 0)

    def test_nguoi_khac_bam_bi_chan(self):
        aid = self.propose("luu01", "propose_purchase_request", {"sku": "SKU-WD", "qty": 40, "reason": "x"})["action_id"]
        self.assertEqual(self.login("admin").post(f"/api/agent/actions/{aid}/confirm").status_code, 404)
        self.assertEqual(self.prs(), 0)

    def test_role_khong_co_quyen(self):
        # Soạn hàng không có tool propose_* và không được gọi API xác nhận
        r = self.propose("soan01", "propose_purchase_request", {"sku": "SKU-WD", "qty": 40, "reason": "x"})
        self.assertIn("Không có quyền", r["error"])
        self.assertEqual(self.login("soan01").post("/api/agent/actions/1/confirm").status_code, 403)

    def test_dieu_chinh_lo_da_doi_thi_khong_ap(self):
        bid = self.batch(self.dry, "WD-ADJ", 200, 50, "DRY")
        aid = self.propose("luu01", "propose_adjust", {"batch_no": "WD-ADJ", "delta": -2, "reason": "kiểm kê thiếu"})["action_id"]
        with self.con:
            dbm.lock(self.con)
            self.con.execute("UPDATE batches SET qty=48 WHERE id=?", (bid,))
        c = self.login("luu01")
        r = c.post(f"/api/agent/actions/{aid}/confirm")
        self.assertEqual(r.status_code, 400)
        self.assertIn("thay đổi", r.get_json()["error"])
        a = self.con.execute("SELECT status, result FROM agent_actions WHERE id=?", (aid,)).fetchone()
        self.assertEqual(a["status"], "proposed")   # nghiệp vụ lỗi -> thẻ vẫn chờ, lý do được ghi
        self.assertIn("thay đổi", a["result"])
        self.assertEqual(self.con.execute("SELECT qty FROM batches WHERE id=?", (bid,)).fetchone()[0], 48)

    def test_dieu_chinh_thanh_cong_ghi_so(self):
        bid = self.batch(self.dry, "WD-OK", 200, 50, "DRY")
        aid = self.propose("luu01", "propose_adjust", {"batch_no": "WD-OK", "delta": -3, "reason": "vỡ 3 thùng"})["action_id"]
        r = self.login("luu01").post(f"/api/agent/actions/{aid}/confirm")
        self.assertEqual(r.status_code, 200, r.get_json())
        self.assertEqual(self.con.execute("SELECT qty FROM batches WHERE id=?", (bid,)).fetchone()[0], 47)
        note = self.con.execute("SELECT note FROM txs WHERE kind='ADJ' ORDER BY id DESC").fetchone()[0]
        self.assertIn(f"Kvis #{aid}", note)

    def test_bam_dup_song_song_chi_1_phieu(self):
        aid = self.propose("luu01", "propose_purchase_request", {"sku": "SKU-WD", "qty": 40, "reason": "x"})["action_id"]
        out = []

        def one():
            out.append(self.login("luu01").post(f"/api/agent/actions/{aid}/confirm").status_code)
        ts = [threading.Thread(target=one) for _ in range(2)]
        for t in ts:
            t.start()
        for t in ts:
            t.join()
        self.assertEqual(sorted(out), [200, 400])
        self.assertEqual(self.prs(), 1)

    def test_toi_da_3_de_xuat_moi_cau(self):
        ctx = {"user_id": self.user("luu01")["id"], "n": 0, "actions": []}
        u = self.user("luu01")
        for i in range(3):
            self.assertIn("action_id", tools.call(self.con, u, "propose_purchase_request",
                                                  json.dumps({"sku": "SKU-WD", "qty": 10 + i, "reason": "x"}), ctx))
        r = tools.call(self.con, u, "propose_purchase_request", json.dumps({"sku": "SKU-WD", "qty": 99, "reason": "x"}), ctx)
        self.assertIn("tối đa", r["error"])


if __name__ == "__main__":
    unittest.main()
