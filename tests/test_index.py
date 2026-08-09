import pytest
from models import NoteIndexEntry
from storage.index import NoteIndexRepository
@pytest.mark.asyncio
async def test_duplicate(tmp_path):
    r=NoteIndexRepository(tmp_path/'i.json');await r.upsert(NoteIndexEntry(slug='matrix',title='Matrix',subject='Math',tags=['algebra'],source='x'));assert (await r.duplicate('Matrix',['algebra']))[1].slug=='matrix'
