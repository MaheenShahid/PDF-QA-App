import os
import re
import torch
import PyPDF2
from sentence_transformers import SentenceTransformer, util
from transformers import pipeline

# Optional dependencies
try:
    import camelot
except Exception:
    camelot = None

try:
    from pdf2image import convert_from_path
    import pytesseract
except Exception:
    convert_from_path = None
    pytesseract = None

# ---------------- Device ----------------
device = "cuda" if torch.cuda.is_available() else "cpu"
print(f"✅ Device set to {device}")

# ---------------- Embedding model ----------------
embedder = SentenceTransformer("all-MiniLM-L6-v2", device=device)

# ---------------- HuggingFace QA model ----------------
qa_model = pipeline(
    "question-answering",
    model="distilbert-base-uncased-distilled-squad",
    device=0 if device == "cuda" else -1
)

# ---------------- Text utils ----------------
SENT_SPLIT = re.compile(r'(?<=[.!?])\s+')

def clean_text(text: str) -> str:
    """Remove junk characters, collapse spaces"""
    if not text:
        return ""
    text = re.sub(r"[^a-zA-Z0-9.,;:!?()'\" \n-]", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

def clean_and_keep(sentence: str) -> bool:
    """Filter out short/noisy lines"""
    s = sentence.strip()
    if len(s.split()) < 8:   # too short
        return False
    low = s.lower()
    if low.startswith(("figure", "table", "references")):
        return False
    if "arxiv" in low:
        return False
    return True

def split_sentences(text: str):
    if not text:
        return []
    text = clean_text(text)
    parts = SENT_SPLIT.split(text.strip())
    return [p.strip() for p in parts if p.strip()]

# ---------------- PDF extraction ----------------
def extract_sentences_from_pdf(pdf_path: str):
    items = []
    filename = os.path.basename(pdf_path)

    # Text (PyPDF2)
    with open(pdf_path, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        for page_num, page in enumerate(reader.pages, start=1):
            try:
                text = page.extract_text()
            except Exception:
                text = ""
            for sent in split_sentences(text or ""):
                if clean_and_keep(sent):
                    items.append((sent, page_num, filename, "text"))

    # Tables (Camelot)
    if camelot:
        try:
            tables = camelot.read_pdf(pdf_path, pages="all")
            for t in tables:
                t_text = "\n".join(["\t".join(row) for row in t.df.values.tolist()])
                for sent in split_sentences(t_text):
                    if clean_and_keep(sent):
                        page_guess = getattr(t, "page", None) or getattr(t, "parsing_report", {}).get("page", None)
                        items.append((sent, page_guess if page_guess else -1, filename, "table"))
        except Exception:
            pass

    # OCR (pdf2image + pytesseract)
    if convert_from_path and pytesseract:
        try:
            pages = convert_from_path(pdf_path, dpi=150)
            for i, im in enumerate(pages, start=1):
                try:
                    ocr_text = pytesseract.image_to_string(im)
                    for sent in split_sentences(ocr_text):
                        if clean_and_keep(sent):
                            items.append((sent, i, filename, "ocr"))
                except Exception:
                    continue
        except Exception:
            pass

    return items

# ---------------- Multi-PDF ingestion ----------------
def build_corpus(pdf_folder: str):
    corpus = []
    for fname in os.listdir(pdf_folder):
        if fname.lower().endswith(".pdf"):
            path = os.path.join(pdf_folder, fname)
            corpus.extend(extract_sentences_from_pdf(path))
    return corpus

# ---------------- Highlighting helpers ----------------
_STOPWORDS = set("""a an the and or but if then else for to of in on at by with from this that these those is are was were be been being what which who whom whose why how when where as into over under between among within without across about into onto""".split())

def make_highlight_regex(question: str):
    toks = re.findall(r"[A-Za-z][A-Za-z\-]{2,}", question.lower())
    toks = [t for t in toks if t not in _STOPWORDS]
    seen = set()
    kept = []
    for t in toks:
        if t not in seen:
            seen.add(t)
            kept.append(re.escape(t))
    if not kept:
        return None
    return re.compile(r"(?i)\b(" + "|".join(kept) + r")\b")

def highlight_span(text: str, q_regex: re.Pattern | None):
    if q_regex is None:
        return text, []
    spans = []
    out = []
    last = 0
    for m in q_regex.finditer(text):
        s, e = m.span()
        spans.append((s, e, text[s:e]))
        out.append(text[last:s])
        out.append("**" + text[s:e] + "**")
        last = e
    out.append(text[last:])
    return "".join(out), spans

# ---------------- Retrieval ----------------
def semantic_search(question, corpus, top_k=8):
    texts = [c[0] for c in corpus]
    q_emb = embedder.encode(question, convert_to_tensor=True)
    d_embs = embedder.encode(texts, convert_to_tensor=True)
    sims = util.pytorch_cos_sim(q_emb, d_embs)[0].cpu().numpy()
    idxs = sims.argsort()[::-1][:top_k]
    return [(i, sims[i]) for i in idxs]

# ---------------- Context expansion ----------------
def get_context(corpus, idx, window=2):
    start = max(0, idx - window)
    end = min(len(corpus), idx + window + 1)
    context = " ".join([corpus[i][0] for i in range(start, end)])
    page = corpus[idx][1]
    file = corpus[idx][2]
    kind = corpus[idx][3]
    return context, page, file, kind

# ---------------- QA main ----------------
def answer_question(pdf_folder_or_file: str, question: str, top_k=3, threshold=0.4, window=3):
    results = []

    # ✅ fix for list-type input (streamlit uploader gives list sometimes)
    if isinstance(pdf_folder_or_file, list):
        if len(pdf_folder_or_file) == 1:
            pdf_folder_or_file = pdf_folder_or_file[0]
        else:
            corpus = []
            for f in pdf_folder_or_file:
                corpus.extend(extract_sentences_from_pdf(f))
            if not corpus:
                return results
            return _run_qa(question, corpus, top_k, threshold, window)

    if os.path.isdir(pdf_folder_or_file):
        corpus = build_corpus(pdf_folder_or_file)
    else:
        corpus = extract_sentences_from_pdf(pdf_folder_or_file)

    if not corpus:
        return results

    return _run_qa(question, corpus, top_k, threshold, window)

def _run_qa(question, corpus, top_k, threshold, window):
    results = []
    hits = semantic_search(question, corpus, top_k=top_k*4)
    q_regex = make_highlight_regex(question)

    for idx, score in hits:
        if score < threshold:
            continue
        raw_context, page, file, kind = get_context(corpus, idx, window=window)
        try:
            qa_out = qa_model(question=question, context=raw_context, max_answer_len=200)
            answer_text = qa_out["answer"].strip()
            if not answer_text:
                answer_text = raw_context
        except Exception:
            answer_text = raw_context

        highlighted, spans = highlight_span(answer_text, q_regex)
        results.append({
            "answer": highlighted,
            "context": raw_context,
            "spans": spans,
            "file": file,
            "page": page if isinstance(page, int) and page > 0 else "N/A",
            "kind": kind,
            "score": float(score)
        })
        if len(results) >= top_k:
            break
    return results
