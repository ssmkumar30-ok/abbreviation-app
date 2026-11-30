import re

import streamlit as st
from bs4 import BeautifulSoup
from docx import Document
from pdfminer.high_level import extract_text as extract_pdf_text

st.title("Abbreviation extraction from file")

file = st.file_uploader(
    "Upload attachment:",
    type=["pdf", "txt", "html", "htm", "docx"],
)


def read_file(uploaded):
    """Return the text content of an uploaded PDF, TXT, HTML or DOCX file."""
    name = uploaded.name.lower()

    if name.endswith(".pdf"):
        return extract_pdf_text(uploaded)

    if name.endswith(".txt"):
        return uploaded.read().decode("utf-8", errors="ignore")

    if name.endswith((".html", ".htm")):
        html = uploaded.read().decode("utf-8", errors="ignore")
        soup = BeautifulSoup(html, "html.parser")
        for tag in soup(["script", "style"]):   # drop code/CSS, keep visible text
            tag.decompose()
        return soup.get_text(separator="\n", strip=True)

    if name.endswith(".docx"):
        doc = Document(uploaded)
        paragraphs = [p.text for p in doc.paragraphs]
        # include text inside tables too
        for table in doc.tables:
            for row in table.rows:
                paragraphs.append(" | ".join(cell.text for cell in row.cells))
        return "\n".join(paragraphs)

    return ""


def find_long_form(short, candidate):
    """Match the abbreviation's letters right-to-left against the preceding text."""
    s_idx, l_idx = len(short) - 1, len(candidate) - 1
    while s_idx >= 0:
        c = short[s_idx].lower()
        if not c.isalnum():              # skip '-' etc. in the abbreviation
            s_idx -= 1
            continue
        # move left until the letter matches; the FIRST letter must start a word
        while (l_idx >= 0 and candidate[l_idx].lower() != c) or \
              (s_idx == 0 and l_idx > 0 and candidate[l_idx - 1].isalnum()):
            l_idx -= 1
        if l_idx < 0:
            return None                  # letters not found -> not a real abbreviation
        l_idx -= 1
        s_idx -= 1
    start = candidate.rfind(" ", 0, l_idx + 1) + 1
    return candidate[start:]


def extract_abbreviations(text):
    results = {}
    seen_keys = set()    # abbreviations already stored (case-insensitive)
    seen_long = set()    # full forms already stored (case-insensitive)

    for m in re.finditer(r"\(([A-Za-z][A-Za-z0-9\-&]{1,9})\)", text):
        short = m.group(1)
        if not any(ch.isupper() for ch in short):    # ignore "(see)", "(and)"
            continue

        # treat plurals as the same abbreviation: "IPCs" -> "IPC"
        if len(short) > 2 and short.endswith("s") and short[:-1].isupper():
            short = short[:-1]

        key = short.lower()
        if key in seen_keys:                         # already have this abbreviation
            continue

        words = text[:m.start()].split()
        n = min(len(short) + 5, len(short) * 2)
        candidate = " ".join(words[-n:])
        long_form = find_long_form(short, candidate)
        if not long_form:
            continue

        long_key = long_form.lower()
        if long_key in seen_long:                    # same full form, different abbreviation
            continue

        results[short] = long_form
        seen_keys.add(key)
        seen_long.add(long_key)

    return results


SMALL = {"of", "and", "the", "in", "for", "on", "to", "a", "an", "by", "with", "i"}


def smart_title(s):
    words = s.split()
    return " ".join(
        w if w.lower() in SMALL and i > 0 else w[0].upper() + w[1:]
        for i, w in enumerate(words)
    )


if st.button("Submit"):
    if file is None:
        st.warning("Please upload a file.")
    else:
        with st.spinner("Reading the document..."):
            text = read_file(file)
        if not text:
            st.warning("No text could be read from the file, so answering without it.")
        text = re.sub(r"-\s*\n\s*(?=[a-z])", "", text)   # rejoin hyphenated line breaks
        text = re.sub(r"\s+", " ", text)                  # tidy remaining whitespace

        results = extract_abbreviations(text)
        st.subheader("Abbreviations Found:")
        if results:
            st.markdown("\n".join(
                f"- **{k}**: {smart_title(v)}"
                for k, v in sorted(results.items(), key=lambda kv: kv[0].lower())
            ))
        else:
            st.info("No abbreviations found.")
