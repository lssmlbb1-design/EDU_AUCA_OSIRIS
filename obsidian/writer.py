import asyncio, os
from .frontmatter import render_frontmatter
from .links import wikilinks
class ObsidianWriter:
    def __init__(self,vault): self.vault=vault
    async def write(self,note,document,subject=None):
        if subject:
            path=self.vault.subject_note_path(subject,note.slug)
        else:
            path=self.vault.note_path(note.slug)
        path.parent.mkdir(parents=True,exist_ok=True)
        body=render_frontmatter(note,document)+"\n"+note.markdown.strip()+"\n"
        if note.related_topics and "## Related" not in body: body+="\n## Related\n"+wikilinks(note.related_topics)+"\n"
        tmp=path.with_suffix(".tmp"); await asyncio.to_thread(tmp.write_text,body,encoding="utf-8"); await asyncio.to_thread(os.replace,tmp,path)
        if subject: await self._update_index(subject,note)
        return path
    async def _update_index(self,subject,note):
        index_path=self.vault.subject_index_path(subject)
        existing=""
        if index_path.exists(): existing=await asyncio.to_thread(index_path.read_text,encoding="utf-8")
        link=f"[[{note.slug}|{note.title}]]"
        if link in existing: return
        lines=existing.splitlines() if existing else [f"# {subject}",""]
        lines.append(link)
        tmp=index_path.with_suffix(".tmp"); await asyncio.to_thread(tmp.write_text,"\n".join(lines)+"\n",encoding="utf-8"); await asyncio.to_thread(os.replace,tmp,index_path)
