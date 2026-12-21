"""spaCy skill phrases and entities with a no-model fallback."""
from functools import lru_cache


@lru_cache(maxsize=1)
def _pipeline():
    import spacy
    try:
        return spacy.load("en_core_web_sm")
    except OSError:
        nlp = spacy.blank("en")
        ruler = nlp.add_pipe("entity_ruler")
        ruler.add_patterns([
            {"label": "DEGREE", "pattern": "Bachelor of Technology"},
            {"label": "DEGREE", "pattern": "Bachelor of Science"},
            {"label": "DEGREE", "pattern": "Master of Science"},
            {"label": "DEGREE", "pattern": "B.Tech"},
            {"label": "DEGREE", "pattern": "M.Tech"},
        ])
        return nlp


@lru_cache(maxsize=1)
def _matcher(aliases_key):
    from spacy.matcher import PhraseMatcher
    nlp = _pipeline()
    matcher = PhraseMatcher(nlp.vocab, attr="LOWER")
    for skill, aliases in aliases_key:
        matcher.add(skill, [nlp.make_doc(alias) for alias in aliases])
    return matcher


def extract_skills(text, aliases):
    nlp = _pipeline()
    key = tuple((skill, tuple(names)) for skill, names in aliases.items())
    doc = nlp.make_doc(text)
    found = {nlp.vocab.strings[match_id] for match_id, _, _ in _matcher(key)(doc)}
    return [skill for skill in aliases if skill in found]


def extract_entities(text):
    doc = _pipeline()(text[:200_000])
    return [{"text": entity.text, "label": entity.label_} for entity in doc.ents
            if entity.label_ in {"PERSON", "ORG", "GPE", "DATE", "DEGREE"}]


def fuzzy_normalize(value, aliases):
    from rapidfuzz import process, fuzz
    choices = {alias: skill for skill, names in aliases.items() for alias in names}
    result = process.extractOne(value.casefold(), choices.keys(), scorer=fuzz.WRatio, score_cutoff=88)
    return choices[result[0]] if result else value.strip()
