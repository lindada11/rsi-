"""Handle tabs, but mistakenly treat the empty string as no result."""
def normalize(text):
    if not text:
        return None
    return text.replace("\t", " ").strip(" ")
