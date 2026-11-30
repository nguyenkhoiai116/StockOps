"""Chạy: python -m unittest tests.test_rag   (RAG tài liệu knowledge/: cắt đoạn, BM25, embedding giả, không gọi mạng)"""
import os
import shutil
import tempfile
import unittest
from unittest import mock

from wms import create_app
from wms import db as dbm
from wms.ai import rag, tools

DOC = """# Tài liệu thử

> Dòng ghi nguồn, bị bỏ qua.

## Nhiệt độ kho mát

Kho mát phải giữ từ 2 đến 8 độ C. Vượt ngưỡng quá 15 phút thì báo kỹ thuật và chuyển hàng sang khu dự phòng.

## Xuất kho FEFO

Lô có hạn sử dụng gần nhất phải xuất trước (FEFO). Không xuất lô đã hết hạn.

## Ngắn

ít chữ
"""


class RagTest(unittest.TestCase):
    def setUp(self):
        self.old, self.tmp = dbm.DB, tempfile.mkdtemp()
        dbm.DB = os.path.join(self.tmp, "test.db")
        create_app()
        self.con = dbm.db()
        rag._cache.update(key=None, mem=None)
        self.env = mock.patch.dict(os.environ, {"LLM_API_KEY": "", "OPENROUTER_API_KEY": ""})
        self.env.start()

    def tearDown(self):
        self.env.stop()
        self.con.close()
        dbm.DB = self.old
        rag._cache.update(key=None, mem=None)
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_cat_doan_theo_muc(self):
        cs = rag.chunks("thu.md", DOC)
        self.assertEqual([c["heading"] for c in cs], ["Nhiệt độ kho mát", "Xuất kho FEFO"])   # mục quá ngắn bị bỏ
        self.assertEqual(cs[0]["title"], "Tài liệu thử")
        self.assertNotIn("ghi nguồn", cs[0]["text"])

    def test_cat_doan_dai(self):
        long = "## Dài\n\n" + "\n\n".join("Đoạn văn số %d " % i + "x" * 600 for i in range(10))
        cs = rag.chunks("dai.md", long)
        self.assertGreater(len(cs), 1)
        self.assertTrue(all(len(c["text"]) <= rag.MAX_CHUNK + 700 for c in cs))

    def test_bm25_khong_dau_van_tim_dung(self):
        cs = rag.chunks("thu.md", DOC)
        with self.con:
            dbm.lock(self.con)
            rag.write(self.con, cs, None, "bm25", "t1")
        r = rag.search(self.con, "kho mat vuot nguong nhiet do")
        self.assertEqual(r[0]["heading"], "Nhiệt độ kho mát")
        self.assertEqual(rag.search(self.con, "hết hạn xuất trước")[0]["heading"], "Xuất kho FEFO")

    def test_embedding_gia_va_lui_ve_bm25_khi_loi(self):
        cs = rag.chunks("thu.md", DOC)
        vec = {"Nhiệt độ kho mát": [1.0, 0.0], "Xuất kho FEFO": [0.0, 1.0]}
        fake = lambda texts, kind, model: [[0.0, 1.0] if kind == "query" else vec[t.split(" - ")[1].split("\n")[0]]
                                           for t in texts]
        with mock.patch.object(rag, "embed", side_effect=fake):
            embs = rag.embed([rag.passage(c) for c in cs], "passage", "api:thu")
            with self.con:
                dbm.lock(self.con)
                rag.write(self.con, cs, embs, "api:thu", "t2")
            r = rag.search(self.con, "câu bất kỳ")
        self.assertEqual(r[0]["heading"], "Xuất kho FEFO")   # vector câu hỏi gần đoạn FEFO
        self.assertIn("api:thu", r[0]["how"])
        with mock.patch.object(rag, "embed", side_effect=RuntimeError("mất mạng")):
            r = rag.search(self.con, "kho mát nhiệt độ")
        self.assertEqual((r[0]["heading"], r[0]["how"]), ("Nhiệt độ kho mát", "bm25"))

    def test_chua_co_chi_muc_van_tim_tren_file(self):
        r = tools.call(self.con, {"role": "picking"}, "search_docs", '{"query": "kho mát vượt ngưỡng 8 độ"}')
        self.assertNotIn("error", r)
        self.assertTrue(r["rows"])
        self.assertTrue(all(x["doc"].endswith(".md") for x in r["rows"]))

    def test_tai_lieu_that_tra_dung_muc(self):
        r = rag.search(self.con, "OTIF tính thế nào", k=3)
        self.assertEqual(r[0]["doc"], "07-chi-so-kpi-va-tro-ly-kvis.md")


if __name__ == "__main__":
    unittest.main()
