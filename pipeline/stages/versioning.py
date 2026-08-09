from datetime import datetime,timezone
from pipeline.stage import PipelineStage
class VersioningStage(PipelineStage):
    name="versioning"
    def __init__(self,vault): self.vault=vault
    async def execute(self,context):
        current=self.vault.note_path(context.note.slug)
        if not current.exists(): return context
        stamp=datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"); rel=f"archive/{context.note.slug}/{stamp}.md"; target=self.vault.root/rel; target.parent.mkdir(parents=True,exist_ok=True); current.replace(target); context.note.prev_version=rel; return context
