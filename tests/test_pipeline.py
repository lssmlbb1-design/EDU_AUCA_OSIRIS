import pytest
from llm.providers.mock import MockLLM
from models import PipelineState,Task
from parser.text import TextParser
from parser.normalizer import TextNormalizer
from pipeline.checkpoint import CheckpointStore
from pipeline.context import PipelineContext
from pipeline.engine import PipelineEngine
from pipeline.stages.extract import ExtractStage
from pipeline.stages.normalize import NormalizeStage
@pytest.mark.asyncio
async def test_pipeline_and_checkpoint(tmp_path):
    src=tmp_path/"x.txt"; src.write_text("  hello   world  ",encoding="utf-8")
    mock=MockLLM(); task=Task(source_path=src); ctx=PipelineContext(task=task,state=PipelineState(task_id=task.id),llm=mock,nbllm=mock)
    engine=PipelineEngine([ExtractStage([TextParser()],1000),NormalizeStage(TextNormalizer())],CheckpointStore(tmp_path/"state"))
    out=await engine.run(ctx); assert out.document.normalized_text==" hello world".strip(); assert (tmp_path/"state"/f"{task.id}.json").exists()
    mock2=MockLLM(); resumed=PipelineContext(task=task,state=PipelineState(task_id=task.id),llm=mock2,nbllm=mock2)
    resumed=await engine.run(resumed); assert resumed.document.normalized_text=="hello world"
