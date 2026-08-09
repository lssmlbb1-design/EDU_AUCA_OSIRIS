import asyncio,hashlib
from pathlib import Path
from .generator import CardGenerator
from .templates import BACK,CARD_CSS,FRONT
class AnkiDeckBuilder:
    def __init__(self,output_dir:Path):self.output_dir=output_dir
    async def build(self,title,cards,source):
        def write():
            try:import genanki
            except ImportError as exc:raise RuntimeError("genanki is required") from exc
            self.output_dir.mkdir(parents=True,exist_ok=True); stable=lambda s:int(hashlib.sha1(s.encode()).hexdigest()[:8],16)
            fields=["Question","Answer","Explanation","Difficulty","Source","SourcePage","LectureRef"]
            model=genanki.Model(stable('edubot-v2-model'),'EduBot v2',fields=[{"name":x} for x in fields],templates=[{"name":"Card","qfmt":FRONT,"afmt":BACK}],css=CARD_CSS); deck=genanki.Deck(stable(title),title)
            for c in CardGenerator().normalize(cards):deck.add_note(genanki.Note(model=model,fields=[c.question,c.answer,c.explanation,str(c.difficulty),c.source or source,str(c.source_page or ''),c.lecture_ref],tags=c.tags))
            path=self.output_dir/f"{title.replace('/','_')}.apkg"; genanki.Package(deck).write_to_file(str(path));return path
        return await asyncio.to_thread(write)
