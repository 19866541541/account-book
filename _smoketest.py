# -*- coding: utf-8 -*-
"""数据层冒烟测试（不依赖 GUI）。"""
import storage
storage.init_db()
with storage.get_conn() as c:
    c.execute("DELETE FROM records")
storage.add_record("expense", "餐饮", 35.5, "午餐", "2026-12-08")
storage.add_record("expense", "交通", 6, "地铁", "2026-12-08")
storage.add_record("income", "工资", 8000, "", "2026-12-01")
e, i = storage.month_summary("2026-12")
assert abs(e - 41.5) < 0.001, e
assert abs(i - 8000) < 0.001, i
assert storage.category_breakdown("2026-12", "expense")[0][0] == "餐饮"
assert len(storage.list_records("2026-12")) == 3
storage.delete_record(1)
assert len(storage.list_records("2026-12")) == 2
print("SMOKETEST PASSED")
