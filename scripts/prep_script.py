#!/usr/bin/env python3
import argparse, json, re, sys
from pathlib import Path

PROFILES = {
    "gemini-tts": {"unit": "words", "limit": 45},
    "elevenlabs": {"unit": "chars", "limit": 2500},
    "piper": {"unit": "chars", "limit": 600, "paragraph": True},
    "generic": {"unit": "chars", "limit": 800},
}

ONES = ["zero","one","two","three","four","five","six","seven","eight","nine","ten","eleven","twelve","thirteen","fourteen","fifteen","sixteen","seventeen","eighteen","nineteen"]
TENS = ["","","twenty","thirty","forty","fifty","sixty","seventy","eighty","ninety"]

def under_thousand(n):
    parts = []
    if n >= 100:
        parts.append(ONES[n // 100] + " hundred")
        n %= 100
    if n >= 20:
        w = TENS[n // 10]
        if n % 10:
            w += " " + ONES[n % 10]
        parts.append(w)
    elif n > 0 or not parts:
        parts.append(ONES[n])
    return " ".join(parts)

def number_to_words(n):
    if n == 0:
        return "zero"
    if n < 0:
        return "minus " + number_to_words(-n)
    parts = []
    for scale, name in [(1_000_000_000, "billion"), (1_000_000, "million"), (1_000, "thousand")]:
        if n >= scale:
            parts.append(under_thousand(n // scale) + " " + name)
            n %= scale
    if n:
        parts.append(under_thousand(n))
    return " ".join(parts)

def year_to_words(y):
    if y == 2000:
        return "two thousand"
    hi, lo = y // 100, y % 100
    hi_w = number_to_words(hi)
    if lo == 0:
        return hi_w + " hundred"
    if lo < 10:
        return hi_w + " oh " + ONES[lo]
    return hi_w + " " + number_to_words(lo)

def decimal_to_words(s):
    whole, frac = s.split(".")
    return number_to_words(int(whole)) + " point " + " ".join(ONES[int(d)] for d in frac)

def split_sentences(text):
    text = text.strip()
    if not text:
        return []
    return [p.strip() for p in re.split(r"(?<=[.!?])\s+", text) if p.strip()]

def measure(text, profile):
    if PROFILES[profile]["unit"] == "words":
        return len(text.split())
    return len(text)

def split_oversized(sentence, profile):
    limit = PROFILES[profile]["limit"]
    if measure(sentence, profile) <= limit:
        return [sentence]
    clauses = [c.strip() for c in re.split(r",\s*", sentence) if c.strip()]
    pieces, cur = [], ""
    for i, cl in enumerate(clauses):
        cand_cl = cl if i == len(clauses) - 1 else cl + ","
        cand = (cur + " " + cand_cl).strip() if cur else cand_cl
        if measure(cand, profile) <= limit:
            cur = cand
        else:
            if cur:
                pieces.append(cur)
            if measure(cand_cl, profile) <= limit:
                cur = cand_cl
            else:
                words = cand_cl.split()
                if PROFILES[profile]["unit"] == "words":
                    for j in range(0, len(words), limit):
                        pieces.append(" ".join(words[j:j+limit]))
                    cur = ""
                else:
                    for j in range(0, len(cand_cl), limit):
                        pieces.append(cand_cl[j:j+limit])
                    cur = ""
    if cur:
        pieces.append(cur)
    return pieces

def chunk_text(paragraphs, profile):
    limit = PROFILES[profile]["limit"]
    chunks = []
    if PROFILES[profile].get("paragraph"):
        for para in paragraphs:
            sentences = split_sentences(para)
            cur = ""
            for s in sentences:
                for piece in split_oversized(s, profile):
                    cand = (cur + " " + piece).strip() if cur else piece
                    if measure(cand, profile) <= limit:
                        cur = cand
                    else:
                        if cur:
                            chunks.append(cur)
                        cur = piece
            if cur:
                chunks.append(cur)
        return chunks
    sentences = []
    for para in paragraphs:
        sentences.extend(split_sentences(para))
    cur = ""
    for s in sentences:
        for piece in split_oversized(s, profile):
            cand = (cur + " " + piece).strip() if cur else piece
            if measure(cand, profile) <= limit:
                cur = cand
            else:
                if cur:
                    chunks.append(cur)
                cur = piece
    if cur:
        chunks.append(cur)
    return chunks

def main():
    ap = argparse.ArgumentParser(description="Prepare a narration script for TTS.")
    ap.add_argument("input")
    ap.add_argument("--profile", default="generic", choices=list(PROFILES))
    ap.add_argument("--pronunciation")
    ap.add_argument("--outdir", required=True)
    args = ap.parse_args()

    raw = Path(args.input).read_text(encoding="utf-8")
    changes = []
    text = raw

    def log(kind, before, after):
        if before != after:
            changes.append(f"{kind}: {before} -> {after}")

    lines = []
    for line in text.splitlines():
        orig = line
        line = re.sub(r"^#{1,6}\s+", "", line)
        line = re.sub(r"^\s*>\s?", "", line)
        line = re.sub(r"^\s*[-*+]\s+", "", line)
        line = re.sub(r"^\s*\d+\.\s+", "", line)
        if line != orig:
            log("markdown", orig.strip(), line.strip())
        lines.append(line)
    text = "\n".join(lines)
    text = re.sub(r"```.*?```", lambda m: m.group(0)[3:-3] if len(m.group(0)) > 6 else "", text, flags=re.S)
    for pat, repl in [(r"!\[([^\]]*)\]\([^)]*\)", r"\1"), (r"\[([^\]]+)\]\([^)]*\)", r"\1"), (r"\*\*([^*]+)\*\*", r"\1"), (r"__([^_]+)__", r"\1"), (r"\*([^*]+)\*", r"\1"), (r"`([^`]+)`", r"\1")]:
        def _sub(m, pat=pat):
            log("markdown", m.group(0), m.group(1))
            return m.group(1)
        text = re.sub(pat, _sub, text)

    for abbr, full in [("Dr", "Doctor"), ("Mr", "Mister"), ("Mrs", "Missus")]:
        def _abbr(m, full=full, abbr=abbr):
            after = full + " " + m.group(1)
            log("abbreviation", f"{abbr}. {m.group(1)}", after)
            return after
        text = re.sub(rf"\b{abbr}\.\s+([A-Z][a-z]+)", _abbr, text)

    def _currency(m):
        num = m.group(1).replace(",", "")
        after = number_to_words(int(num)) + " rupees"
        log("currency", m.group(0), after)
        return after
    text = re.sub(r"\b(?:Rs\.?|PKR)\s*([\d,]+(?:\.\d+)?)", lambda m: _currency_decimal(m, log) if "." in m.group(1) else _currency(m), text)
    text = re.sub(r"\b([\d,]+(?:\.\d+)?)\s*(?:Rs\.?|PKR)\b", lambda m: _currency_after(m, log), text)

    def _percent(m):
        raw_num = m.group(1)
        if "." in raw_num:
            after = decimal_to_words(raw_num.replace(",", "")) + " percent"
        else:
            after = number_to_words(int(raw_num.replace(",", ""))) + " percent"
        log("percent", m.group(0), after)
        return after
    text = re.sub(r"([\d,]+(?:\.\d+)?)\s*%", _percent, text)

    def _decimal(m):
        after = decimal_to_words(m.group(0))
        log("decimal", m.group(0), after)
        return after
    text = re.sub(r"\b\d+\.\d+\b", _decimal, text)

    def _year_or_number(m):
        token = m.group(0)
        n = int(token.replace(",", ""))
        if "," not in token and 1100 <= n <= 2099:
            after = year_to_words(n)
            log("year", token, after)
        else:
            after = number_to_words(n)
            log("number", token, after)
        return after
    text = re.sub(r"\b\d{1,3}(?:,\d{3})+\b|\b\d+\b", _year_or_number, text)

    if args.pronunciation:
        p = Path(args.pronunciation)
        if p.exists():
            mapping = json.loads(p.read_text(encoding="utf-8"))
            for src, dst in mapping.items():
                def _pron(m, src=src, dst=dst):
                    w = m.group(0)
                    if w.isupper():
                        after = dst.upper()
                    elif w[0].isupper():
                        after = dst[0].upper() + dst[1:]
                    else:
                        after = dst[0].lower() + dst[1:] if dst else dst
                    log("pronunciation", w, after)
                    return after
                text = re.sub(rf"\b{re.escape(src)}\b", _pron, text, flags=re.IGNORECASE)

    paragraphs = [re.sub(r"\s+", " ", p).strip() for p in re.split(r"\n\s*\n|\n", text) if p.strip()]
    chunks = chunk_text(paragraphs, args.profile)

    outdir = Path(args.outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    for old in outdir.glob("chunk-*.txt"):
        old.unlink()
    total_words = 0
    for i, chunk in enumerate(chunks, 1):
        (outdir / f"chunk-{i:02d}.txt").write_text(chunk + "\n", encoding="utf-8")
        total_words += len(chunk.split())
    (outdir / "changes.log").write_text("\n".join(changes) + ("\n" if changes else ""), encoding="utf-8")
    est = total_words / 150
    print(f"profile: {args.profile}")
    print(f"chunks: {len(chunks)}")
    print(f"words: {total_words}")
    print(f"est. minutes: {est:.1f}")
    print(f"changes: {len(changes)}")
    return 0

def _currency_decimal(m, log):
    num = m.group(1).replace(",", "")
    after = decimal_to_words(num) + " rupees"
    log("currency", m.group(0), after)
    return after

def _currency_after(m, log):
    raw_num = m.group(1)
    if "." in raw_num:
        after = decimal_to_words(raw_num.replace(",", "")) + " rupees"
    else:
        after = number_to_words(int(raw_num.replace(",", ""))) + " rupees"
    log("currency", m.group(0), after)
    return after

if __name__ == "__main__":
    sys.exit(main())
