"""主題的單一真相源：顯示名稱（API B、C 用）與關鍵字判斷（matched_topics 用）。

名稱與順序照 docs/api-contract.md 第 1 節，順序就是畫面上卡片的順序。
"""
import re

TOPICS: tuple[dict[str, str], ...] = (
    {"id": "housing", "name": "居住與租屋", "description": "讓每一個家，都能安穩落腳"},
    {"id": "parenting", "name": "育兒與家庭", "description": "陪伴孩子，也支持照顧者"},
    {"id": "elderly", "name": "長者與照顧", "description": "把照顧的路，走得更安心"},
    {"id": "work", "name": "工作與就學", "description": "為下一步，找到新的可能"},
)

TOPIC_PATTERNS: dict[str, re.Pattern[str]] = {
    "housing": re.compile(r"租|房|住"),
    "parenting": re.compile(r"孩|育|孕|家庭|寶寶"),
    "elderly": re.compile(r"老|長者|長輩|照顧|長照"),
    "work": re.compile(r"工作|失業|離職|學|職"),
}


def match_topics(text: str) -> list[str]:
    return [topic for topic, pattern in TOPIC_PATTERNS.items() if pattern.search(text)]
