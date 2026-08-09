from anki.generator import CardGenerator
from models.anki_card import AnkiCard
def test_deduplicates_cards():
    c=AnkiCard(question="Q",answer="A")
    assert len(CardGenerator().normalize([c,c]))==1
