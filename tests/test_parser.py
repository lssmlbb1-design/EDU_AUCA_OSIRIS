import pytest
from parser.text import TextParser
@pytest.mark.asyncio
async def test_text_loading(tmp_path):
    p=tmp_path/"a.txt"; p.write_text("hello",encoding="utf-8")
    d=await TextParser().parse(p); assert d.raw_text=="hello"
