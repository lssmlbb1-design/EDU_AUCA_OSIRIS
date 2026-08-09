from datetime import date
from .deadlines import upcoming_deadlines
async def build_today(service,index,day=None):
    day=day or date.today(); schedule=await service.get_schedule(day); deadlines=await upcoming_deadlines(service,7,day); notes=await index.load(); lines=[f"Сегодня: {day:%d.%m.%Y}"]
    for syllabus,item in schedule:
        found=next((n for n in notes.notes if n.subject.casefold()==syllabus.course.casefold()),None); deadline=next((d for s,d in deadlines if s.course==syllabus.course),None)
        lines += [f"{syllabus.course}: {item.name}",f"Преподаватель: {syllabus.teacher}",f"Конспект: {found.slug+'.md' if found else 'не найден'}",f"Дедлайн: {deadline.name+' '+deadline.date.isoformat() if deadline else 'нет в ближайшие 7 дней'}"]
    return "\n".join(lines if schedule else lines+["Пар по силлабусам не найдено."])
