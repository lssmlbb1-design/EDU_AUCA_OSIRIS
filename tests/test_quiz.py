import pytest
from models import Quiz,QuizQuestion
from quiz.checker import QuizChecker
from storage.quiz_history import QuizHistory
@pytest.mark.asyncio
async def test_quiz_score(tmp_path):
    q=Quiz(topic='x',questions=[QuizQuestion(prompt='?',choices=['a','b'],correct_index=0,area='a')]);r=await QuizChecker(QuizHistory(tmp_path/'h.json')).check(q,[1]);assert r.score==0 and r.weak_areas==['a']
