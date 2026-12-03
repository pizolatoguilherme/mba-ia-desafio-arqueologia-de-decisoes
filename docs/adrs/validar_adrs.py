#!/usr/bin/env python3
"""Valida docs/adrs contra os critérios do enunciado (estrutura, evidências, datas, relações, índice)."""
import re
import subprocess
import sys
from pathlib import Path

REPO = Path(sys.argv[1]).resolve()
ADRS = REPO / "docs" / "adrs"
STATUS = {"Proposed", "Accepted", "Rejected", "Deprecated", "Superseded"}
REL_TERMS = ["supersedes", "superseded by", "amends", "amended by", "depends on", "relates to"]
INVERSE = {"supersedes": "superseded by", "superseded by": "supersedes", "amends": "amended by", "amended by": "amends"}
NAME = re.compile(r"^ADR-(\d{3})-[a-z0-9]+(?:-[a-z0-9]+)*\.md$")
errors = []


def git(*args):
    return subprocess.run(["git", "-C", str(REPO), *args], capture_output=True, text=True)


def err(msg):
    errors.append(msg)


slack_ts = set()
for f in (REPO / "contexto" / "slack").glob("*.md"):
    slack_ts |= set(re.findall(r"^\[(\d{4}-\d{2}-\d{2} \d{2}:\d{2})\]", f.read_text(), re.M))

files = sorted(p for p in ADRS.iterdir() if p.name.startswith("ADR-"))
adrs = {}
for p in files:
    m = NAME.match(p.name)
    if not m:
        err(f"{p.name}: nome fora do padrão")
        continue
    adrs[int(m.group(1))] = p

nums = sorted(adrs)
if nums != list(range(1, len(nums) + 1)):
    err(f"numeração com buraco: {nums}")
if not 8 <= len(nums) <= 16:
    err(f"quantidade fora da faixa: {len(nums)}")

meta = {}
for n in nums:
    p = adrs[n]
    text = p.read_text()
    name = p.name
    st = re.search(r"^- \*\*Status:\*\* (\w+)\s*$", text, re.M)
    dt = re.search(r"^- \*\*Data:\*\* (\d{4}-\d{2}-\d{2})\s*$", text, re.M)
    if not st or st.group(1) not in STATUS:
        err(f"{name}: status ausente ou inválido")
    if not dt:
        err(f"{name}: data ausente ou fora do formato")
    rels = []
    for term in REL_TERMS:
        for line in re.findall(rf"^- \*\*{term}:\*\* (.+)$", text, re.M):
            for target in re.findall(r"\]\((ADR-(\d{3})-[^)]+\.md)\)", line):
                rels.append((term, int(target[1])))
                if not (ADRS / target[0]).exists():
                    err(f"{name}: link de relação quebrado {target[0]}")
    meta[n] = {"status": st.group(1) if st else None, "date": dt.group(1) if dt else None, "rels": rels, "text": text}

    for sec in [r"## Contexto e problema", r"## Opções consideradas", r"## Decisão", r"## Consequências",
                r"### Positivas", r"### Negativas", r"## Evidências"]:
        if not re.search(rf"^{sec}\s*$", text, re.M):
            err(f"{name}: seção ausente: {sec}")

    hashes = set(re.findall(r"`([0-9a-f]{7,40})`", text))
    if not hashes:
        err(f"{name}: nenhum hash citado")
    commit_dates = {}
    for h in hashes:
        if git("cat-file", "-e", h).returncode != 0:
            err(f"{name}: hash inexistente {h}")
        else:
            commit_dates[h] = git("log", "-1", "--format=%ad", "--date=short", h).stdout.strip()
    paths = set(re.findall(r"`((?:app|config|database|docker|docs|contexto|resources|routes|scripts|tests|public)/[^`\s]+|"
                           r"\.env\.example|composer\.json|docker-compose\.yml|webpack\.mix\.js|phpunit\.xml|README\.md)`", text))
    if not paths:
        err(f"{name}: nenhum caminho citado")
    for path in paths:
        if not git("log", "main", "--oneline", "-1", "--", path).stdout.strip():
            err(f"{name}: caminho inexistente no histórico {path}")
    for ts in re.findall(r"\[(\d{4}-\d{2}-\d{2} \d{2}:\d{2})\]", text):
        if ts not in slack_ts:
            err(f"{name}: timestamp de Slack citado não existe: {ts}")
    for bad in re.findall(r"\[(\d{4}-\d{2}-\d{2})\]", text):
        err(f"{name}: referência de data sem hora (não verificável): [{bad}]")
    # data coincide com commit citado ou rastro citado
    d = meta[n]["date"]
    rastro_dates = set(re.findall(r"contexto/[a-z]+/(\d{4}-\d{2}-\d{2})-", text)) | {t[:10] for t in re.findall(r"\[(\d{4}-\d{2}-\d{2}) \d{2}:\d{2}\]", text)}
    rastro_dates |= set(re.findall(r"docs/postmortems/(\d{4}-\d{2}-\d{2})-", text))
    if "contexto/emails/2022-05-03-dpo-criptografia.md" in text:
        rastro_dates.add("2022-05-04")  # resposta do Rafael na mesma thread
    if d and d not in set(commit_dates.values()) and d not in rastro_dates:
        err(f"{name}: data {d} não coincide com commit nem rastro citado")
    if "Needs Input" in text and not re.search(r"\*\*Needs Input:\*\*", text):
        err(f"{name}: Needs Input sem a marcação em negrito")

# ordem das datas
prev = None
for n in nums:
    d = meta[n]["date"]
    if prev and d and d < prev:
        err(f"ADR-{n:03d}: data {d} anterior à da ADR anterior ({prev})")
    prev = d or prev

# simetria e status
pairs = set()
for n in nums:
    for term, t in meta[n]["rels"]:
        pairs.add(tuple(sorted((n, t))))
        if term in INVERSE:
            if (INVERSE[term], n) not in meta[t]["rels"]:
                err(f"ADR-{n:03d} {term} ADR-{t:03d}, mas a recíproca '{INVERSE[term]}' não existe")
        if term == "superseded by" and meta[n]["status"] != "Superseded":
            err(f"ADR-{n:03d}: superseded by sem status Superseded")
    if meta[n]["status"] == "Superseded" and not any(term == "superseded by" for term, _ in meta[n]["rels"]):
        err(f"ADR-{n:03d}: status Superseded sem superseded by")

# índice
idx = ADRS / "README.md"
if idx.exists():
    itext = idx.read_text()
    for n in nums:
        if adrs[n].name not in itext:
            err(f"índice não linka {adrs[n].name}")
        row = re.search(rf"^\|\s*\[?ADR-{n:03d}.*$", itext, re.M)
        if not row or meta[n]["status"] not in row.group(0) or meta[n]["date"] not in row.group(0):
            err(f"índice: linha da ADR-{n:03d} sem status/data corretos")
    mer = re.search(r"```mermaid\n(.*?)```", itext, re.S)
    if not mer:
        err("índice sem bloco mermaid")
    else:
        arrows = set()
        for a, b in re.findall(r"ADR(\d{3})\s*[-.=]+[^>]*?>\s*(?:\|[^|]*\|\s*)?ADR(\d{3})", mer.group(1)):
            arrows.add(tuple(sorted((int(a), int(b)))))
        if arrows != pairs:
            err(f"mermaid x metadados: só no diagrama {sorted(arrows - pairs)}; só nos metadados {sorted(pairs - arrows)}")
else:
    err("docs/adrs/README.md ausente")

print(f"{len(nums)} ADRs, {len(pairs)} pares de relação")
for n in nums:
    print(f"ADR-{n:03d} {meta[n]['date']} {meta[n]['status']:<10} {[(t, f'{x:03d}') for t, x in meta[n]['rels']]}")
if errors:
    print("\nERROS:")
    print("\n".join(f"- {e}" for e in errors))
    sys.exit(1)
print("\nOK: nenhum erro")
