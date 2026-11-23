class FakeVoikko:
    def __init__(self):
        self.terminated = False
        self.invalid = {"näppäinmistö", "kirjotusvirhe", "ilmotuksen", "kolleega", "perusteelisen"}

    def spell(self, word):
        return word.lower() not in self.invalid

    def suggest(self, word):
        return ["korjaus", "vaihtoehto"]

    def analyze(self, word):
        compounds = {
            "kirjoitusvirhe": 2,
            "sähköposti": 2,
            "postiviestit": 2,
            "sähköpostiviestit": 3,
            "työpöydällä": 2,
            "käyttöliittymän": 2,
            "käyttöliittymä": 2,
            "autoon": 1,
            "omakoti": 2,
        }
        count = compounds.get(word.lower(), 1)
        if word.lower() == "oma":
            return [{"CLASS": "nimisana_laatusana", "STRUCTURE": "=ppp"}]
        if word.lower() == "on":
            return [{"CLASS": "teonsana", "STRUCTURE": "=pp"}]
        return [{"CLASS": "nimisana", "STRUCTURE": "=p" * count}]

    def terminate(self):
        self.terminated = True


