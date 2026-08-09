import pytest
from storage.graph import GraphRepository
@pytest.mark.asyncio
async def test_bidirectional_graph(tmp_path):
    r=GraphRepository(tmp_path/'g.json');g=await r.update('a',['b']);assert g['a']==['b'] and g['b']==['a']
