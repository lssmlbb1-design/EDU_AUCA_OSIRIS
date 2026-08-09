import asyncio,json,os
from pathlib import Path
from models import AnkiCard,Document,ExtractedTopic,Note,PipelineState,Syllabus
class CheckpointStore:
    def __init__(self,state_dir:Path): self.state_dir=state_dir
    def path_for(self,task_id): return self.state_dir/f"{task_id}.json"
    async def restore(self,c):
        p=self.path_for(c.task.id)
        if not p.exists():return c
        d=json.loads(await asyncio.to_thread(p.read_text,encoding="utf-8")); c.state=PipelineState.model_validate(d["state"])
        for key,model in [("document",Document),("syllabus",Syllabus),("note",Note)]:
            if d.get(key): setattr(c,key,model.model_validate(d[key]))
        c.extracted_topics=[ExtractedTopic.model_validate(x) for x in d.get("extracted_topics",[])]; c.cards=[AnkiCard.model_validate(x) for x in d.get("cards",[])]
        for k in ["summary_title","summary","topics","duplicate_slug","duplicate_score"]:
            if k in d:setattr(c,k,d[k])
        c.merge_paths=[Path(x) for x in d.get("merge_paths",[])]; c.note_path=Path(d["note_path"]) if d.get("note_path") else None; c.deck_path=Path(d["deck_path"]) if d.get("deck_path") else None; return c
    async def save(self,c):
        self.state_dir.mkdir(parents=True,exist_ok=True); p=self.path_for(c.task.id); tmp=p.with_suffix('.tmp')
        dump=lambda x:x.model_dump(mode='json') if x else None
        d={"state":dump(c.state),"document":dump(c.document),"syllabus":dump(c.syllabus),"extracted_topics":[dump(x) for x in c.extracted_topics],"merge_paths":[str(x) for x in c.merge_paths],"summary_title":c.summary_title,"summary":c.summary,"topics":c.topics,"note":dump(c.note),"cards":[dump(x) for x in c.cards],"duplicate_slug":c.duplicate_slug,"duplicate_score":c.duplicate_score,"note_path":str(c.note_path) if c.note_path else None,"deck_path":str(c.deck_path) if c.deck_path else None}
        await asyncio.to_thread(tmp.write_text,json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8'); await asyncio.to_thread(os.replace,tmp,p)
