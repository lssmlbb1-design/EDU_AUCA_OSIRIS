from models import QuizResult
class QuizChecker:
    def __init__(self,history):self.history=history
    async def check(self,quiz,answers):
        if len(answers)!=len(quiz.questions):raise ValueError("answer count mismatch")
        correct=[a==q.correct_index for a,q in zip(answers,quiz.questions)]; weak=sorted({q.area for q,ok in zip(quiz.questions,correct) if not ok})
        result=QuizResult(topic=quiz.topic,score=sum(correct),total=len(correct),weak_areas=weak,answers=answers); await self.history.add(result);return result
