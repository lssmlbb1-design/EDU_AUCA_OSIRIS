import pytest
from models import Document,Note
from obsidian.vault import Vault
from obsidian.writer import ObsidianWriter
@pytest.mark.asyncio
async def test_obsidian_file(tmp_path):
    d=Document(title="x",source_path=tmp_path/"x.txt",source_type="text")
    n=Note(title="X",slug="x",source_id=d.id,markdown="# X",related_topics=["Y"])
    p=await ObsidianWriter(Vault(tmp_path/"vault")).write(n,d)
    assert "[[Y]]" in p.read_text(encoding="utf-8")
