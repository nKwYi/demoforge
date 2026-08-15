"""Local fake data generator — stdlib only, no external deps.

Implements Chinese-aware fake data (姓名 / 邮箱 / 手机 / 地址 / 公司名) plus
field-name-driven value dispatch used by the mock-api skill.
"""
from __future__ import annotations

import random
import re
from datetime import datetime, timedelta
from typing import Any


# --- Chinese name / address / company pools ---------------------------------

CN_SURNAMES = [
    "王", "李", "张", "刘", "陈", "杨", "黄", "赵", "吴", "周",
    "徐", "孙", "马", "朱", "胡", "郭", "何", "高", "林", "罗",
    "郑", "梁", "谢", "宋", "唐", "许", "韩", "冯", "邓", "曹",
]

CN_GIVEN = [
    "伟", "芳", "娜", "敏", "静", "丽", "强", "磊", "军", "洋",
    "勇", "艳", "杰", "娟", "涛", "明", "超", "秀英", "霞", "平",
    "刚", "桂英", "鹏", "华", "婷", "慧", "倩", "建华", "志强", "小红",
    "建国", "小明", "晓东", "丽华", "文博", "佳琪", "雨彤", "梓涵", "昊然", "子轩",
]

CN_CITIES = [
    "北京", "上海", "广州", "深圳", "杭州", "成都", "南京", "武汉",
    "西安", "重庆", "苏州", "天津", "长沙", "青岛", "宁波", "无锡",
    "厦门", "福州", "济南", "合肥",
]

CN_DISTRICTS = [
    "朝阳区", "海淀区", "浦东新区", "天河区", "南山区", "西湖区", "武侯区",
    "鼓楼区", "雁塔区", "渝中区", "姑苏区", "和平区", "芙蓉区", "市南区",
]

CN_STREETS = [
    "人民路", "中山路", "解放路", "建国路", "复兴路", "文化路", "和平路",
    "建设路", "光明路", "青年路", "学院路", "科技路", "创新大道",
]

EN_FIRST = [
    "James", "Mary", "John", "Patricia", "Robert", "Jennifer", "Michael",
    "Linda", "William", "Elizabeth", "David", "Barbara", "Richard", "Susan",
    "Joseph", "Jessica", "Thomas", "Sarah", "Charles", "Karen", "Chris",
    "Nancy", "Daniel", "Lisa", "Matthew", "Margaret", "Anthony", "Betty",
]
EN_LAST = [
    "Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller",
    "Davis", "Rodriguez", "Martinez", "Hernandez", "Lopez", "Wilson",
    "Anderson", "Taylor", "Thomas", "Moore", "Jackson", "Martin", "Lee",
]

EMAIL_DOMAINS = [
    "gmail.com", "qq.com", "163.com", "outlook.com", "yahoo.com",
    "example.com", "test.com", "hotmail.com",
]

COMPANY_BODY = [
    "科技", "信息", "智能", "云", "数据", "网络", "传媒", "教育",
    "医疗", "金融", "电子", "物联", "文化", "商务", "能源",
]
COMPANY_SUFFIX = [
    "有限公司", "股份有限公司", "科技公司", "集团", "工作室", "控股",
]

PRODUCT_ADJ = ["智能", "便携", "静音", "无线", "蓝牙", "高清", "极速", "轻巧", "专业", "全新"]
PRODUCT_NOUN = ["Pro", "Plus", "Ultra", "Max", "Mini", "Lite", "Studio", "Hub", "Kit", "One"]

STATUS_POOL = ["active", "inactive", "pending", "archived", "completed", "cancelled"]
ROLE_POOL = ["admin", "user", "guest", "vip", "manager", "operator"]
ORDER_STATUS = ["created", "paid", "shipped", "delivered", "refunded", "cancelled"]
TEXT_POOL = ["高效", "专业", "智能", "便捷", "安全", "可靠", "用户", "体验", "性能", "品质", "创新", "领先"]


# --- The faker --------------------------------------------------------------

class LocalFaker:
    """Stateless-style fake data factory (instance is RNG-bearing, not pool-bearing)."""

    def __init__(self, seed: int | None = 42, realism: str = "realistic") -> None:
        self.rng = random.Random(seed)
        self.realism = realism
        self._id_counter = 0
        # Honor a per-instance seed for determinism
        random.seed(seed)

    # ---- Primitive generators --------------------------------------------

    def _next_id(self) -> int:
        self._id_counter += 1
        return self._id_counter

    def name(self) -> str:
        """Chinese full name."""
        return self.rng.choice(CN_SURNAMES) + self.rng.choice(CN_GIVEN) + self.rng.choice(CN_GIVEN)

    def english_name(self) -> str:
        return f"{self.rng.choice(EN_FIRST)} {self.rng.choice(EN_LAST)}"

    def email(self, name_hint: str | None = None) -> str:
        if name_hint is None:
            name_hint = self.english_name()
        handle = re.sub(r"\s+", ".", name_hint.lower())
        handle = re.sub(r"[^a-z0-9.]", "", handle) or "user"
        return f"{handle}{self.rng.randint(1, 999)}@{self.rng.choice(EMAIL_DOMAINS)}"

    def phone(self) -> str:
        prefix = self.rng.choice(["138", "139", "150", "151", "152", "158", "186", "188", "199", "133", "180"])
        tail = "".join(str(self.rng.randint(0, 9)) for _ in range(8))
        return prefix + tail

    def address(self) -> str:
        return (
            f"{self.rng.choice(CN_CITIES)}{self.rng.choice(CN_DISTRICTS)}"
            f"{self.rng.choice(CN_STREETS)}{self.rng.randint(1, 999)}号"
            f"{self.rng.randint(1, 50)}栋{self.rng.randint(101, 2099)}室"
        )

    def company(self) -> str:
        return f"{self.rng.choice(CN_CITIES)}{self.rng.choice(COMPANY_BODY)}{self.rng.choice(COMPANY_SUFFIX)}"

    def product_name(self) -> str:
        return f"{self.rng.choice(PRODUCT_ADJ)}{self.rng.choice(COMPANY_BODY)}{self.rng.choice(PRODUCT_NOUN)}"

    def sentence(self, min_words: int = 4, max_words: int = 10) -> str:
        n = self.rng.randint(min_words, max_words)
        return "".join(self.rng.choice(TEXT_POOL) for _ in range(n))

    def paragraph(self) -> str:
        return "。".join(self.sentence(3, 6) for _ in range(self.rng.randint(2, 4))) + "。"

    def price(self, low: float = 9.9, high: float = 9999.0) -> float:
        return round(self.rng.uniform(low, high), 2)

    def iso_datetime(self, start_year: int = 2024) -> str:
        delta = timedelta(
            days=self.rng.randint(0, 365),
            hours=self.rng.randint(0, 23),
            minutes=self.rng.randint(0, 59),
        )
        return (datetime(start_year, 1, 1) + delta).isoformat(timespec="seconds")

    def url(self) -> str:
        return f"https://picsum.photos/seed/{self.rng.randint(1, 99999)}/300/200"

    # ---- Field-name dispatch ---------------------------------------------

    def generate_for_field(self, field_name: str) -> Any:
        """Return a fake value inferred from the field name."""
        fname = field_name.lower().strip()

        # Primary key
        if fname == "id" or fname == "uuid":
            return self._next_id()

        # Timestamps
        if fname in ("createdat", "updatedat", "deletedat") or (
            fname.endswith("at") and not fname.endswith("cat")
        ):
            return self.iso_datetime()

        # Booleans
        if (
            fname.startswith("is")
            or fname in ("active", "enabled", "verified", "deleted", "archived")
            or fname.endswith("active")
            or fname.endswith("enabled")
        ):
            return self.rng.choice([True, False])

        # Foreign key: somethingId / something_id
        if fname.endswith("id") and len(fname) > 2:
            return self.rng.randint(1, 50)

        # Email / phone / address / name
        if "email" in fname:
            return self.email()
        if "phone" in fname or "mobile" in fname or "tel" in fname:
            return self.phone()
        if "address" in fname:
            return self.address()
        if fname == "name" or fname == "username" or fname == "fullname":
            return self.name() if self.realism == "realistic" else self.english_name()
        if fname.endswith("name"):
            return self.name() if self.realism == "realistic" else self.english_name()
        if "company" in fname or "org" in fname or fname == "vendor":
            return self.company()
        if fname == "title" or fname == "subject":
            return self.sentence(2, 4)
        if (
            "description" in fname
            or fname == "bio"
            or "content" in fname
            or "comment" in fname
            or "notes" in fname
            or "remark" in fname
        ):
            return self.paragraph()
        if fname == "status" or fname == "state":
            return self.rng.choice(STATUS_POOL)
        if fname == "role":
            return self.rng.choice(ROLE_POOL)
        if fname == "orderstatus" or fname == "paymentstatus":
            return self.rng.choice(ORDER_STATUS)
        if fname == "category" or fname == "type":
            return self.rng.choice(TEXT_POOL + ["A", "B", "C", "D"])

        # Numbers
        if any(k in fname for k in ("price", "amount", "total", "cost", "fee", "rate", "salary")):
            return self.price()
        if any(k in fname for k in ("count", "quantity", "qty", "stock", "num", "age", "score", "rank")):
            return self.rng.randint(0, 1000)

        # URL / media
        if any(k in fname for k in ("url", "image", "avatar", "photo", "thumbnail", "cover")):
            return self.url()

        # Date (not datetime)
        if "date" in fname or fname.endswith("on") and "tion" not in fname:
            return self.iso_datetime()[:10]

        # Default
        if self.realism == "placeholder":
            return f"sample_{fname}_{self.rng.randint(1, 9999)}"
        return self.sentence(2, 4)


__all__ = ["LocalFaker"]
