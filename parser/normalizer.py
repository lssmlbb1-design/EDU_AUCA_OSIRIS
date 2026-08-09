import re, unicodedata
class TextNormalizer:
    def normalize(self,text:str)->str:
        text=unicodedata.normalize("NFKC",text).replace("\x00","")
        text=re.sub(r"[ \t]+"," ",text)
        text=re.sub(r"\n{3,}","\n\n",text)
        return "\n".join(line.rstrip() for line in text.splitlines()).strip()
