"""爬蟲的 HTML 文字擷取測試：不連網路，用固定 HTML 驗證。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))

from crawl_welfares import extract_text  # noqa: E402

HTML = """
<html><head><title>育嬰留職停薪津貼</title><style>.x{color:red}</style></head>
<body>
<nav>首頁 關於我們</nav>
<script>var tracker = 1;</script>
<main><h1>育嬰留職停薪津貼</h1><p>每名子女最長可領 6 個月。</p>
<p>可透過 e 化服務系統線上申辦。</p></main>
<footer>版權所有</footer>
</body></html>
"""


def test_extract_text_keeps_main_content_drops_noise():
    title, text = extract_text(HTML)
    assert title == "育嬰留職停薪津貼"
    assert "每名子女最長可領 6 個月" in text
    assert "tracker" not in text
    assert "color:red" not in text
