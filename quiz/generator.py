from llm.base import LLMProvider
from models import Quiz
SYSTEM='Return only JSON: {"topic":str,"questions":[{"prompt":str,"choices":[str],"correct_index":int,"explanation":str,"area":str}]}. Produce 5-10 questions and exactly one valid answer per question.'
class QuizGenerator:
    def __init__(self,llm:LLMProvider):self.llm=llm
    async def generate(self,topic,source):return await self.llm.generate_json(f"Topic:{topic}\nStudy material:{source}",Quiz,SYSTEM)
