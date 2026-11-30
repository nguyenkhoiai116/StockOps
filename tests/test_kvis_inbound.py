import unittest
from unittest import mock

from tests.test_workflows import Base
from wms.ai import tools


class KvisInboundIntegrationTest(Base):
    def test_assistant_receives_current_po_context(self):
        client = self.login("nhap01")
        po_id = self.po(client, self.dry, 25)
        po_no = self.con.execute("SELECT po_no FROM pos WHERE id=?", (po_id,)).fetchone()[0]

        with mock.patch("wms.features.inbound.agent.ask", return_value={
            "reply": "## Kết luận\n\nCần bổ sung ASN.", "model": "test", "mode": "agent", "tools": [],
            "steps": 1, "actions": [], "sources": [],
        }) as ask:
            response = client.post("/api/ai/assistant", json={
                "text": "PO này còn blocker nào?", "po_id": po_id,
            })

        self.assertEqual(response.status_code, 200, response.get_json())
        self.assertEqual(response.get_json()["format"], "markdown")
        self.assertIn("## Kết luận", response.get_json()["reply_markdown"])
        page = ask.call_args.kwargs["page"]   # đã gộp vào Kvis chung: PO đang chọn đi theo ngữ cảnh trang
        self.assertEqual(page["name"], "inbound")
        self.assertIn(po_no, page["po"])
        self.assertIn("PO CONTEXT", page["po"])
        self.assertIn("ASN=-", page["po"])
        self.assertEqual(ask.call_args.kwargs["fmt"], "markdown")

    def test_assistant_rejects_unknown_po_context(self):
        client = self.login("nhap01")
        with mock.patch("wms.features.inbound.agent.ask") as ask:
            response = client.post("/api/ai/assistant", json={"text": "Phân tích", "po_id": 999999})
        self.assertEqual(response.status_code, 404)
        ask.assert_not_called()


class KvisInboundSafetyTest(unittest.TestCase):
    def test_tool_catalog_has_no_write_capability(self):
        # Tool ghi duy nhất được phép là propose_* (chỉ ghi agent_actions)
        writers = {n for n, t in tools.TOOLS.items() if t.get("write")}
        self.assertTrue(writers)
        self.assertTrue(all(n.startswith("propose_") for n in writers))
        self.assertTrue(all(not t.get("write") for n, t in tools.TOOLS.items() if not n.startswith("propose_")))

    def test_tool_rejects_malformed_json_without_touching_database(self):
        con = mock.Mock()
        result = tools.call(con, {"role": "inbound", "id": 1}, "get_po_detail", "not-json")
        self.assertIn("error", result)
        con.execute.assert_not_called()


if __name__ == "__main__":
    unittest.main()
