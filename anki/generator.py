from models.anki_card import AnkiCard
class CardGenerator:
    def normalize(self,cards:list[AnkiCard])->list[AnkiCard]:
        seen=set(); result=[]
        for card in cards:
            key=card.question.casefold().strip()
            if key not in seen: seen.add(key); result.append(card)
        return result
