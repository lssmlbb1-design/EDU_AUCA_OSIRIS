from typing import Optional
from pydantic import BaseModel
from models import GradeEntry,Syllabus
SCALE={"A":93,"A-":90,"B+":87,"B":83,"B-":80,"C+":77,"C":73,"C-":70,"D":60,"F":0}
LETTER_BY_SCORE={v:k for k,v in sorted(SCALE.items(),key=lambda x:-x[1])}
def score_to_letter(score:float)->str:
    for letter,threshold in sorted(SCALE.items(),key=lambda x:-x[1]):
        if score>=threshold: return letter
    return "F"
class GPAResult(BaseModel):
    course:str; current_percent:float; current_letter:str
    target_letter:str; target_percent:float
    remaining_weight:float; required_average:Optional[float]
    feasible:bool; next_opportunity:Optional[str]=None
    completed_count:int=0; total_count:int=0; missing:list[str]=[]; max_possible:float=0
class FullGPAResult(BaseModel):
    target:str; overall_current:float; overall_letter:str
    subjects:list[GPAResult]; needs_action:list[GPAResult]; already_met:list[GPAResult]
    summary:str
def calculate(syllabus:Syllabus,grades:list[GradeEntry],target='A'):
    if target not in SCALE:raise ValueError(f"unknown target: {target}")
    by_name={g.assignment.casefold():g for g in grades if g.course.casefold()==syllabus.course.casefold()}
    earned=0.;remaining=0.;next_item=None; completed=0; total=0; missing=[]
    max_possible=0.
    for item in syllabus.grading:
        if item.weight is None:continue
        total+=1; max_possible+=item.weight*100
        grade=by_name.get(item.name.casefold())
        if grade:
            earned+=item.weight*(grade.earned/grade.maximum); completed+=1
        else:
            remaining+=item.weight; next_item=next_item or item; missing.append(item.name)
    need=SCALE[target]-earned; required=None if remaining<=0 else max(0,need/remaining*100)
    current_letter=score_to_letter(earned)
    return GPAResult(
        course=syllabus.course,current_percent=round(earned,2),current_letter=current_letter,
        target_letter=target,target_percent=SCALE[target],
        remaining_weight=round(remaining,2),required_average=round(required,2) if required is not None else None,
        feasible=earned>=SCALE[target] if remaining<=0 else required<=100,
        next_opportunity=next_item.name if next_item else None,
        completed_count=completed,total_count=total,missing=missing,max_possible=round(max_possible,2)
    )
def calculate_all(syllabi:list[Syllabus],grades:list[GradeEntry],target='A')->FullGPAResult:
    results=[calculate(s,grades,target) for s in syllabi]
    needs=[r for r in results if not r.feasible or r.remaining_weight>0]
    met=[r for r in results if r.feasible and r.remaining_weight<=0]
    overall=sum(r.current_percent for r in results)/len(results) if results else 0
    lines=[]
    for r in results:
        if r.remaining_weight<=0 and r.feasible:
            lines.append(f"  {r.course}: {r.current_letter} ({r.current_percent}%) — ЦЕЛЬ ДОСТИГНУТА")
        elif not r.feasible:
            lines.append(f"  {r.course}: {r.current_letter} ({r.current_percent}%) — НЕВОЗМОЖНО (нужно {r.required_average}%)")
        else:
            lines.append(f"  {r.course}: {r.current_letter} ({r.current_percent}%) → нужно {r.required_average}% с {r.missing[0] if r.missing else '?'}")
    summary=f"GPA: {score_to_letter(overall)} ({overall:.1f}%)\nЦель: {target} ({SCALE[target]}%)\n\n"+"\n".join(lines)
    return FullGPAResult(target=target,overall_current=round(overall,2),overall_letter=score_to_letter(overall),subjects=results,needs_action=needs,already_met=met,summary=summary)
