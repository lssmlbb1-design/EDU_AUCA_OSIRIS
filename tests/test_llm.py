import pytest
from llm.providers.mock import MockLLM
from llm.schemas.responses import SummaryResponse
@pytest.mark.asyncio
async def test_mock_llm_validates_json():
    r=await MockLLM().generate_json("x",SummaryResponse,"summary")
    assert r.title=="Mock Summary"
