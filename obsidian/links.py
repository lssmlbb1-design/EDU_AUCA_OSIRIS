def wikilinks(topics:list[str])->str:
    return "\n".join(f"[[{topic}]]" for topic in dict.fromkeys(t.strip() for t in topics if t.strip()))
