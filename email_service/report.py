import base64
from email.mime.text import MIMEText
from .auth import credentials
def build_report(deadlines,gpa_results,recommendations):
    lines=['EduBot daily report','','Deadlines:']+[f"- {s.course}: {x.name} ({x.date})" for s,x in deadlines]+['','GPA:']+[f"- {x.course}: {x.current_percent}% -> {x.target_letter}, required {x.required_average}%" for x in gpa_results]+['','Review:']+[f"- {x}" for x in recommendations]
    return '\n'.join(lines)
def build_fake_report(deadlines,gpa_results,recommendations):
    lines=['[FAKE] EduBot daily report','','Deadlines (фейковые):']+[f"- {s.course}: {x.name} ({x.date})" for s,x in deadlines]+['','GPA (фейковые):']+[f"- {x.course}: {x.current_percent}% -> {x.target_letter}, required {x.required_average}%" for x in gpa_results]+['','Review:']+[f"- {x}" for x in recommendations]
    return '\n'.join(lines)
def send(settings,body):
    if settings.mode_fake_data:
        return {"id":"fake_message","labelIds":["FAKE"]}
    if not settings.gmail_sender or not settings.gmail_recipient:raise ValueError('Gmail sender/recipient are required')
    msg=MIMEText(body);msg['to']=settings.gmail_recipient;msg['from']=settings.gmail_sender;msg['subject']='EduBot daily report';raw=base64.urlsafe_b64encode(msg.as_bytes()).decode()
    return build('gmail','v1',credentials=credentials(settings)).users().messages().send(userId='me',body={'raw':raw}).execute()
