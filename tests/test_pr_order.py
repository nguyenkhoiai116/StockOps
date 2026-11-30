"""Phiếu YCMH Tồn kho lập -> Quản lý kho duyệt -> Nhập hàng thấy phiếu và bấm Đặt hàng lập PO chờ nhận."""
import unittest

from wms.db import day

from tests.test_workflows import Base


class PrOrderTest(Base):
    def lap_va_duyet(self):
        s = self.login("luu01")
        r = s.post("/api/storage/purchase-requests", json={
            "items": [{"product_id": self.dry, "qty": 50}, {"product_id": self.chl, "qty": 30}], "needed_date": day(3)})
        self.assertEqual(r.status_code, 200, r.get_json())
        rid = r.get_json()["id"]
        inb = self.login("nhap01")
        # Chưa duyệt: Nhập hàng chưa thấy, chưa đặt được
        self.assertEqual(inb.get("/api/inbound/purchase-requests").get_json()["items"], [])
        self.assertEqual(inb.post(f"/api/inbound/purchase-requests/{rid}/order", json={}).status_code, 400)
        a = self.login("admin")
        self.assertEqual(a.post(f"/api/storage/purchase-requests/{rid}/approve", json={"action": "approve"}).status_code, 200)
        return rid, inb

    def test_duyet_xong_nhap_hang_thay_va_dat_hang(self):
        rid, inb = self.lap_va_duyet()
        items = inb.get("/api/inbound/purchase-requests").get_json()["items"]
        self.assertEqual([x["id"] for x in items], [rid])
        self.assertEqual(len(items[0]["items"]), 2)
        # Kênh Nhập hàng nhận tin báo
        msgs = inb.get("/api/collab/messages?channel=inbound").get_json()["messages"]
        self.assertTrue(any("Chờ đặt hàng" in m["body"] for m in msgs))
        # Việc cần làm của Nhập hàng có mục chờ đặt hàng
        self.assertIn("pr_order", [t["key"] for t in inb.get("/api/tasks").get_json()["items"]])

        po_before = self.val("SELECT COUNT(*) FROM pos")
        r = inb.post(f"/api/inbound/purchase-requests/{rid}/order", json={})
        self.assertEqual(r.status_code, 200, r.get_json())
        self.assertEqual(len(r.get_json()["po_nos"]), 2)
        self.assertEqual(self.val("SELECT COUNT(*) FROM pos"), po_before + 2)
        self.assertEqual(self.val("SELECT COUNT(*) FROM pos WHERE eta=?", (day(3),)), 2)   # ngày về = ngày cần hàng
        # Đặt rồi: biến khỏi danh sách, không đặt lại được
        self.assertEqual(inb.get("/api/inbound/purchase-requests").get_json()["items"], [])
        self.assertEqual(inb.post(f"/api/inbound/purchase-requests/{rid}/order", json={}).status_code, 400)

    def test_luu_kho_khong_dat_hang_duoc(self):
        rid, _ = self.lap_va_duyet()
        self.assertEqual(self.login("luu01").post(f"/api/inbound/purchase-requests/{rid}/order", json={}).status_code, 403)


if __name__ == "__main__":
    unittest.main()
