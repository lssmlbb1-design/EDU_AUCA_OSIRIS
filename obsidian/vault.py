import os
from pathlib import Path
class Vault:
    def __init__(self,root:Path,education_root:Path=None,merged_dir:Path=None):
        self.root=root.expanduser().resolve()
        self.education_root=(education_root or self.root/"Education_AUCA").expanduser().resolve()
        self.merged_dir=(merged_dir or self.root/"lectures"/"merged").expanduser().resolve()
    def note_path(self,slug:str)->Path:
        path=(self.root/f"{slug}.md").resolve()
        if self.root not in path.parents: raise ValueError("unsafe note path")
        return path
    def subject_dir(self,subject:str)->Path:
        d=self.education_root/subject; d.mkdir(parents=True,exist_ok=True); return d
    def subject_note_path(self,subject:str,slug:str)->Path:
        path=(self.subject_dir(subject)/f"{slug}.md").resolve()
        if self.education_root not in path.parents: raise ValueError("unsafe subject note path")
        return path
    def subject_index_path(self,subject:str)->Path:
        return self.subject_dir(subject)/"_index.md"
    def merged_path(self,filename:str)->Path:
        self.merged_dir.mkdir(parents=True,exist_ok=True); return self.merged_dir/filename
    def list_subjects(self)->list[str]:
        if not self.education_root.exists(): return []
        return sorted([d.name for d in self.education_root.iterdir() if d.is_dir()])
