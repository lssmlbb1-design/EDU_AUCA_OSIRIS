import yaml
from models import Document,Note
def render_frontmatter(note:Note,document:Document):
    data={"title":note.title,"subject":note.subject,"tags":note.tags,"source":str(document.source_path),"source_pages":note.source_pages,"lecture_ref":note.lecture_ref,"created":document.created_at.isoformat(),"updated":note.updated_at.isoformat(),"version":note.version,"prev_version":note.prev_version}
    return "---\n"+yaml.safe_dump(data,allow_unicode=True,sort_keys=False).strip()+"\n---\n"
