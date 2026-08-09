SUMMARY_SYSTEM='Return only valid JSON: {"title":str,"summary":str,"topics":[str]}. Preserve page citations like [PAGE 3].'
NOTE_SYSTEM='Return only valid JSON: {"title":str,"markdown":str,"tags":[str],"related_topics":[str],"source_pages":[int]}. Cite claims with source pages when provided.'
ANKI_SYSTEM='Return only a JSON array: {"question":str,"answer":str,"explanation":str,"difficulty":1..5,"tags":[str],"source":str,"source_page":int|null,"lecture_ref":str}. Use only supplied facts.'
TOPIC_SYSTEM='Return only a JSON array: {"topic":str,"summary":str,"keywords":[str],"formulas":[str],"definitions":[str],"source_pages":[int]}. Each summary should be concise, target about 300 words, and preserve source pages.'
