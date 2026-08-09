import logging, time
from datetime import datetime, timezone
from models.pipeline_state import StageRecord, StageStatus
from .checkpoint import CheckpointStore
from .context import PipelineContext
from .stage import PipelineStage
log=logging.getLogger(__name__)
class PipelineEngine:
    def __init__(self,stages:list[PipelineStage],checkpoints:CheckpointStore): self.stages,self.checkpoints=stages,checkpoints
    async def run(self,context:PipelineContext,resume:bool=True)->PipelineContext:
        context=await self.checkpoints.restore(context) if resume else context
        for stage in self.stages:
            record=context.state.stages.get(stage.name,StageRecord())
            if resume and record.status==StageStatus.COMPLETED: continue
            context.state.current_stage=stage.name; record.status=StageStatus.RUNNING; record.started_at=datetime.now(timezone.utc); record.error=None
            context.state.stages[stage.name]=record; await self.checkpoints.save(context); started=time.perf_counter()
            try:
                context=await stage.execute(context)
                record.status=StageStatus.COMPLETED; record.finished_at=datetime.now(timezone.utc); context.state.current_stage=None
                log.info("pipeline_stage stage=%s seconds=%.3f",stage.name,time.perf_counter()-started)
            except Exception as exc:
                record.status=StageStatus.FAILED; record.error=str(exc); record.finished_at=datetime.now(timezone.utc)
                await self.checkpoints.save(context); log.exception("pipeline_failed stage=%s",stage.name); raise
            await self.checkpoints.save(context)
        return context
