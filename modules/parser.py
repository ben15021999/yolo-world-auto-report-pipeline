import spacy
from utils.timestamp import parse_srt

nlp = spacy.load("en_core_web_lg")


def load_transcript(path):
    return parse_srt(path)


def process_sentences(transcript_blocks):
    sentences = []
    for block in transcript_blocks:
        doc = nlp(block["text"])
        for sent in doc.sents:
            if len(sent) >= 4 and any(tok.dep_ == "nsubj" for tok in sent):
                sentences.append({
                    "start": block["start"],
                    "end": block["end"],
                    "text": sent.text.strip()
                })
    return sentences


def extract_noun_phrases(sentence):
    doc = nlp(sentence)
    return [chunk.text for chunk in doc.noun_chunks]


def extract_phrases(sentence):
    doc = nlp(sentence)
    return [sent.text for sent in doc.sents]


def extract_clean_phrases(sentence):
    doc = nlp(sentence)
    phrases = []
    for chunk in doc.noun_chunks:
        # Get the full subtree
        subtree = list(chunk.root.subtree)
        phrase = [
            token.text for token in subtree if not token.is_stop and token.is_alpha]
        if phrase:
            phrases.append(" ".join(phrase))
    return phrases


def extract_clauses(sentence):
    doc = nlp(sentence)
    clauses = []

    for sent in doc.sents:
        root = sent.root
        clause = ' '.join([token.text for token in root.subtree])
        clauses.append(clause)

    return clauses
