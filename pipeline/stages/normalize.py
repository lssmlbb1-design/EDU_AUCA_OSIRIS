from parser.normalizer import TextNormalizer
from pipeline.stage import PipelineStage
class NormalizeStage(PipelineStage):
    name="normalize"
    def __init__(self,normalizer:TextNormalizer): self.normalizer=normalizer
    async def execute(self,context):
        if not context.document: raise ValueError("document is missing")
        context.document.normalized_text=self.normalizer.normalize(context.document.raw_text)
        if not context.document.normalized_text: raise ValueError("document contains no extractable text; OCR is required")
        return context
