from datetime import date,timedelta
from models import GradingItem,Syllabus
from pipeline.stages.anki import AnkiStage
def test_exam_priority_is_capped():
    s=Syllabus(course='x',source_path='x',grading=[GradingItem(name='Exam',kind='exam',date=date.today()+timedelta(days=1))]);assert AnkiStage(30,4).priority(s)==4
