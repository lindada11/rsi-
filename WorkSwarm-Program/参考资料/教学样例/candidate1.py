"""Collapse consecutive ASCII spaces while preserving non-space characters."""
def normalize(text):
    return " ".join(part for part in text.split(" ") if part)
