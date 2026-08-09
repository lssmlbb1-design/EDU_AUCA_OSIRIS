from datetime import date
from models import Syllabus,GradingItem
def test_syllabus_weights():
    s=Syllabus(course='Math',source_path='x.txt',grading=[GradingItem(name='Exam',weight=50,date=date.today())]);assert s.grading[0].weight==50
