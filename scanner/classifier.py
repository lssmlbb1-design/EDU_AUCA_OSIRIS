SYSTEM="You are a university subject classifier. Given a filename and text excerpt, return ONLY a JSON object: {\"subject\": \"Subject Name\", \"confidence\": 0.0-1.0}. Use existing subject names when possible. Examples: Математика, Физика, Программирование, Информатика, История, Языки."
from llm.base import LLMProvider
class SubjectClassifier:
    def __init__(self,llm:LLMProvider): self.llm=llm
    async def classify(self,filename:str,excerpt:str,max_chars:int=3000)->str:
        excerpt=excerpt[:max_chars]
        prompt=f"Filename: {filename}\n\nExcerpt:\n{excerpt}"
        try:
            result=await self.llm.generate_json(prompt,dict,SYSTEM)
            return result.get("subject","General")
        except Exception:
            return self._fallback(filename)
    def _fallback(self,filename:str)->str:
        name=filename.lower()
        keywords={"math":"Математика","алгебр":"Математика","анализ":"Математика","физик":"Физика","phys":"Физика","програм":"Программирование","код":"Программирование","python":"Программирование","истор":"История","язык":"Языки","english":"Языки","англ":"Языки"}
        for kw,subj in keywords.items():
            if kw in name: return subj
        return "General"
