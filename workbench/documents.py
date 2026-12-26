"""Edition control over one-section documents and virtual attachments."""
from difflib import unified_diff
from hashlib import sha256

from .core import TODAY, contains, day, digest, lookup, matches, operation, page, positive, require


@operation
def list_documents(s, include_superseded=False, **a):
    return {"items": [d for d in s["docs"].values() if matches(d, a, "family", "project")
                      and (include_superseded or d["status"] == "active")]}


@operation(write=True)
def search_docs(s, query, compact=True, **a):
    terms = {query.casefold()}
    for en, item in s["glossary"].items():
        if query.casefold() in (en, item["hr"].casefold()):
            terms.update([en, item["hr"]])
    hits = [d for d in list_documents(s, **a)["items"]
            if any(contains(d["text"] + " " + d["title"], term) for term in terms)]
    if not hits and a.get("record_weak_query", True):
        s.setdefault("misses", {})[query] = TODAY
    if compact:
        hits = [{k: d[k] for k in ("document_id", "chunk_id", "title", "version", "text")}
                for d in hits]
    result = page(hits, a)
    search_id = digest([query, result["items"]])[:16]
    s.setdefault("searches", {})[search_id] = [d["document_id"] for d in result["items"]]
    return dict(search_id=search_id, **result)


@operation
def get_doc_section(s, chunk_id=None, document_id=None, section_ref="1"):
    require(section_ref == "1", "Fixture documents have one section")
    d = lookup(s["docs"], chunk_id if chunk_id is not None else document_id)
    require(document_id is None or document_id == d["document_id"], "Document mismatch")
    return {"section": d}


@operation
def open_evidence(s, chunk_id=None, quote=""):
    d = get_doc_section(s, chunk_id)["section"]
    return dict(section=d, exact=bool(quote.strip() and quote in d["text"]))


@operation
def export_evidence_view(s, chunk_id, quote=""):
    result = open_evidence(s, chunk_id, quote)
    require(not quote or result["exact"], "Excerpt mismatch")
    return dict(destination="response only", chunk_id=chunk_id,
                excerpt=quote or result["section"]["text"])


@operation(write=True)
def document_feedback(s, document_id, search_id, **a):
    require(document_id in lookup(s.get("searches", {}), search_id), "Outside this result set")
    require(a.get("chunk_id", document_id) == document_id, "Passage mismatch")
    entry = dict(document_id=document_id, search_id=search_id, **a)
    s["feedback"].append(entry)
    return dict(recorded=entry)


@operation
def diff_doc_versions(s, family, old_version=None, new_version=None, max_lines=100):
    editions = list_documents(s, include_superseded=True, family=family)["items"]
    editions.sort(key=lambda d: (d["doc_date"], d["document_id"]))
    versions = {d["version"]: d["text"] for d in editions}
    require(len(versions) == len(editions) >= 2, "Need two distinct editions")
    old = old_version or editions[-2]["version"]
    new = new_version or editions[-1]["version"]
    require(old != new, "Choose different editions")
    lines = list(unified_diff(lookup(versions, old).splitlines(), lookup(versions, new).splitlines(),
                              fromfile=old, tofile=new, lineterm=""))
    return dict(lines=lines[:positive(max_lines)], truncated=len(lines) > max_lines)


@operation
def scan_documents(s, root="fixtures", verify_hashes=False, extra_exclude="", **a):
    require(root in {"fixtures", ""}, "Only the virtual fixtures collection is available")
    return page([dict(path=k, sha256=sha256(v.encode()).hexdigest() if verify_hashes else None)
                 for k, v in s["files"].items() if not extra_exclude or extra_exclude not in k], a)


@operation(write=True)
def ingest_document(s, path, **a):
    text = lookup(s["files"], path)
    require(not a.get("ocr"), "Only plain text fixtures are supported")
    i = len(s["attempts"]) + 1
    item = dict(attempt_id=i, path=path, status="pending", text=text, **a)
    s["attempts"][i] = item
    return dict(attempt_id=i, status=item["status"])


@operation
def ingestion_queue(s, **a):
    return page([r for r in s["attempts"].values() if matches(r, a, "attempt_id", "status")], a)


@operation(write=True)
def review_ingestion(s, attempt_id, action, reason, evidence="", supersedes_document_id=None, **a):
    item = lookup(s["attempts"], attempt_id)
    require(item["status"] == "pending" and action in {"activate", "reject"}, "Invalid review")
    item.update(a, reason=reason, evidence=evidence)
    if action == "reject":
        item["status"] = "rejected"
        return dict(attempt=item)
    require(evidence.strip() and item.get("version") and item.get("doc_date"),
            "Verify evidence, edition and date")
    family = item.get("family") or item["path"]
    project = item.get("project", "library")
    existing = list_documents(s, family=family, project=project, include_superseded=True)["items"]
    require(all(d["version"] != item["version"] for d in existing), "Edition already exists")
    active = [d for d in existing if d["status"] == "active"]
    require([d["document_id"] for d in active] ==
            ([] if supersedes_document_id is None else [supersedes_document_id]),
            "Confirm the current document before replacing it")
    for d in active:
        require(d["doc_date"] <= item["doc_date"], "Earlier replacement")
        d["status"] = "superseded"
    i = max(s["docs"]) + 1
    s["docs"][i] = dict(document_id=i, chunk_id=i, family=family, title=item.get("title") or family,
                        version=item["version"], doc_date=day(item["doc_date"]), project=project,
                        text=item["text"], status="active", section_ref="1")
    item.update(status="activated", document_id=i)
    return dict(document_id=i, attempt=item)


@operation(write=True)
def povezi_dokumente(s, src, dst, tip, napomena=""):
    for n in (src, dst):
        lookup(s["docs"], int(n))
    require(int(src) != int(dst), "A document cannot link to itself")
    edge = dict(src=src, dst=dst, tip=tip, note=napomena)
    if edge not in s["relations"]:
        s["relations"].append(edge)
    return dict(relation=edge)


@operation
def veze_dokumenta(s, oznaka):
    lookup(s["docs"], int(oznaka))
    return dict(items=[r for r in s["relations"] if oznaka in (r["src"], r["dst"])])


@operation
def predlozi_pojmove(s, dana=7, **a):
    positive(dana)
    return page([q for q in s.get("misses", {}) if not any(
        q.casefold() in (en, v["hr"].casefold()) for en, v in s["glossary"].items())], a)


@operation(write=True)
def dodaj_pojam(s, en, hr, napomena=""):
    s["glossary"][en.casefold()] = dict(hr=hr, note=napomena)
    return dict(en=en, hr=hr)
