import re
import unicodedata


def normalize(text):
    text = unicodedata.normalize("NFKC", text).replace("\u0640", "")
    text = re.sub("[\u064b-\u065f\u0670]", "", text)
    return " ".join(text.lower().split())
