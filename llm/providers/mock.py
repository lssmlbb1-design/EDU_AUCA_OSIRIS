import json
from llm.base import LLMProvider
class MockLLM(LLMProvider):
    def __init__(self,responses=None,**kwargs): super().__init__(model="mock",**kwargs); self.responses=list(responses or [])
    async def _complete(self,prompt,system=None):
        if self.responses:return self.responses.pop(0)
        s=(system or '').lower()
        if 'keywords' in s:return json.dumps([{"topic":"Mock Topic","summary":"A deterministic topic summary.","keywords":["mock"],"formulas":[],"definitions":[],"source_pages":[1]}])
        if 'choices' in s:return json.dumps({"topic":"Mock","questions":[{"prompt":"Pick A","choices":["A","B"],"correct_index":0,"explanation":"A is correct","area":"mock"}]})
        if 'question' in s:return json.dumps([{"question":"What is the main idea?","answer":"The supplied material's main idea.","explanation":"Mock","difficulty":1,"tags":["mock"],"source":"mock","source_page":1,"lecture_ref":""}])
        if 'markdown' in s:return json.dumps({"title":"Mock Note","markdown":"# Mock Note\n\nMock content.","tags":["mock"],"related_topics":[],"source_pages":[1]})
        if 'grading' in s:return json.dumps({"course":"Mock Course","teacher":"Teacher","summary":"Summary","grading":[],"schedule":[]})
        return json.dumps({"title":"Mock Summary","summary":"A deterministic summary.","topics":["mock"]})
