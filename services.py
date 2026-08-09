from anki.deck import AnkiDeckBuilder
from config.pipeline import enabled_stages
from llm.factory import create_llm,create_nbllm
from obsidian.vault import Vault
from obsidian.writer import ObsidianWriter
from parser.docx import DocxParser
from parser.markdown import MarkdownParser
from parser.normalizer import TextNormalizer
from parser.pdf import PDFParser
from parser.text import TextParser
from pipeline.checkpoint import CheckpointStore
from pipeline.engine import PipelineEngine
from pipeline.stages.anki import AnkiStage
from pipeline.stages.dedup import DedupStage
from pipeline.stages.extract import ExtractStage
from pipeline.stages.extract_topics import ExtractTopicsStage
from pipeline.stages.graph import GraphStage
from pipeline.stages.normalize import NormalizeStage
from pipeline.stages.note import NoteGenerationStage
from pipeline.stages.summary import SummaryStage
from pipeline.stages.syllabus_context import SyllabusContextStage
from pipeline.stages.versioning import VersioningStage
from pipeline.stages.write import WriteOutputsStage
from storage.graph import GraphRepository
from storage.index import NoteIndexRepository
from syllabus.cache import SyllabusCache
from syllabus.loader import SyllabusLoader
from syllabus.parser import SyllabusParser
from syllabus.service import SyllabusService
class Services:
    def __init__(self,s):
        self.settings=s;self.llm=create_llm(s);self.nbllm=create_nbllm(s);self.vault=Vault(s.obsidian_vault,s.education_root,s.merged_dir);self.index=NoteIndexRepository(s.index_file);self.graph=GraphRepository(s.graph_file)
        self.syllabi=SyllabusService(SyllabusLoader(s.syllabus_dir,s.max_source_bytes),SyllabusParser(self.llm),SyllabusCache(s.syllabus_cache_file))
    def pipeline(self):
        s=self.settings
        all_stages=[ExtractStage([PDFParser(),DocxParser(),MarkdownParser(),TextParser()],s.max_source_bytes),NormalizeStage(TextNormalizer()),ExtractTopicsStage(self.vault.root/'merge',s.max_context_chars),SyllabusContextStage(self.syllabi),SummaryStage(s.max_context_chars),NoteGenerationStage(),DedupStage(self.index,s.duplicate_threshold),AnkiStage(s.priority_days_threshold,s.max_priority_multiplier),GraphStage(self.graph),VersioningStage(self.vault),WriteOutputsStage(ObsidianWriter(self.vault),AnkiDeckBuilder(s.anki_output_dir),self.index,self.vault)]
        enabled=enabled_stages(s.pipeline_config)
        stages=[stage for stage in all_stages if stage.name in enabled]
        required={"extract","normalize","summarize","generate_note","write_outputs"}
        missing=required-enabled
        if missing: raise ValueError(f"required pipeline stages disabled: {sorted(missing)}")
        return PipelineEngine(stages,CheckpointStore(s.state_dir))
