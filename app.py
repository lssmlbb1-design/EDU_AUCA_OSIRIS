import argparse,asyncio,json,logging.config
from pathlib import Path
import yaml
from config.settings import Settings
from models import PipelineState,Task
from pipeline.context import PipelineContext
from scheduler.daily import build_today
from services import Services

def logging_setup():
    Path('logs').mkdir(exist_ok=True)
    with Path('config/logging.yaml').open(encoding='utf-8') as f:logging.config.dictConfig(yaml.safe_load(f))
def parser():
    p=argparse.ArgumentParser(prog='edubot');sub=p.add_subparsers(dest='command',required=True)
    x=sub.add_parser('process');x.add_argument('source',type=Path);x.add_argument('--subject');x.add_argument('--task-id');x.add_argument('--no-resume',action='store_true')
    sub.add_parser('today');sub.add_parser('graph');q=sub.add_parser('search');q.add_argument('query');q=sub.add_parser('quiz');q.add_argument('topic');q.add_argument('--answers',help='comma-separated zero-based answer indexes')
    q=sub.add_parser('gpa');q.add_argument('course');q.add_argument('--target',default=None)
    sub.add_parser('email')
    return p
async def main():
    args=parser().parse_args();logging_setup();s=Settings();svc=Services(s)
    if args.command=='process':
        from uuid import UUID
        task=Task(id=UUID(args.task_id),source_path=args.source,requested_subject=args.subject) if args.task_id else Task(source_path=args.source,requested_subject=args.subject)
        ctx=PipelineContext(task=task,state=PipelineState(task_id=task.id),llm=svc.llm,nbllm=svc.nbllm);out=await svc.pipeline().run(ctx,resume=not args.no_resume);print(f"task_id={task.id}\nnote={out.note_path}\nanki={out.deck_path}")
    elif args.command=='today':print(await build_today(svc.syllabi,svc.index))
    elif args.command=='graph':print(json.dumps(await svc.graph.get(),ensure_ascii=False,indent=2))
    elif args.command=='search':
        for n in await svc.index.search(args.query):print(f"{n.title} [{n.subject}] -> {n.slug}.md")
    elif args.command=='quiz':
        from quiz.generator import QuizGenerator
        from quiz.checker import QuizChecker
        from storage.quiz_history import QuizHistory
        matches=await svc.index.search(args.topic)
        if not matches:raise SystemExit('No indexed note found')
        note=svc.vault.note_path(matches[0].slug).read_text(encoding='utf-8');quiz=await QuizGenerator(svc.llm).generate(args.topic,note)
        if not args.answers:
            print(quiz.model_dump_json(indent=2));return
        answers=[int(x) for x in args.answers.split(',')];result=await QuizChecker(QuizHistory(s.quiz_history_file)).check(quiz,answers);print(result.model_dump_json(indent=2))
    elif args.command=='gpa':
        from gpa.calculator import calculate
        from storage.json_store import AtomicJSONStore
        from models import GradeEntry
        syl=await svc.syllabi.get_syllabus(args.course)
        if not syl:raise SystemExit('Syllabus not found')
        grades=[GradeEntry.model_validate(x) for x in await AtomicJSONStore(s.grades_file,[]).read()];print(calculate(syl,grades,args.target or s.target_letter).model_dump_json(indent=2))
    elif args.command=='email':
        from email_service.report import build_report,send
        from scheduler.deadlines import upcoming_deadlines
        body=build_report(await upcoming_deadlines(svc.syllabi,s.deadline_remind_days),[],[]);print(send(s,body))
if __name__=='__main__':asyncio.run(main())
