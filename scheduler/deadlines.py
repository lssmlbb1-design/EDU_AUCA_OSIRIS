from datetime import date,timedelta
async def upcoming_deadlines(service,days=7,now=None):
    now=now or date.today(); end=now+timedelta(days=days)
    return sorted([(s,x) for s in await service.all() for x in s.grading if x.date and now<=x.date<=end],key=lambda pair:pair[1].date)
