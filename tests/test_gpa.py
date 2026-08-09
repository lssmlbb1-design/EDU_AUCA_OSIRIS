from datetime import date
from gpa.calculator import calculate
from models import GradeEntry,GradingItem,Syllabus
def test_gpa_required_average():
    s=Syllabus(course='Math',source_path='x',grading=[GradingItem(name='A',weight=50),GradingItem(name='B',weight=50)])
    r=calculate(s,[GradeEntry(course='Math',assignment='A',earned=45,maximum=50,date=date.today())],'A');assert r.required_average==96
