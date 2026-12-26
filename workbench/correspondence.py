"""A closed mailbox with resumable searches, attachment review and drafts only."""
from hashlib import sha256

from .core import contains, day, digest, lookup, matches, operation, page, positive, require
from .documents import ingest_document


@operation
def list_folders(s):
    return dict(store="library", folders=sorted({m["folder_path"] for m in s["mail"]}))


@operation
def get_store_stats(s):
    dates = [m["date"] for m in s["mail"]]
    return dict(total=len(dates), first=min(dates), last=max(dates), **list_folders(s))


def select(s, a):
    require(a.get("store_name") in (None, "library"), "Unknown store")
    require(a.get("date_timezone", "UTC") == "UTC", "Fixtures use UTC dates")
    start = day(a.get("date_from") or "0001-01-01")
    stop = day(a.get("date_to") or "9999-12-31")
    require(start <= stop, "Inverted range")
    if a.get("folder_path"):
        require(a["folder_path"] in list_folders(s)["folders"], "Unknown folder")
    return [m for m in s["mail"] if start <= m["date"] <= stop
            and matches(m, a, "folder_path", "sender")
            and (not a.get("domain") or m["sender"].split("@")[1] == a["domain"])
            and contains(m["body"], a.get("body_contains"))
            and contains(m["subject"], a.get("subject_contains"))
            and contains(m["subject"] + " " + m["body"], a.get("query"))]


def window(items, filters, cursor, size):
    token = digest([filters, items])
    offset = 0
    if cursor:
        prefix, _, index = cursor.partition(".")
        require(prefix == token and index.isdigit(), "Wrong continuation for this search")
        offset = int(index)
        require(0 < offset < len(items), "Continuation out of bounds")
    result = page(items, {"offset": offset, "limit": size})
    more = result.pop("next_offset")
    return dict(**result, cursor=f"{token}.{more}" if more else None, complete=more is None)


@operation
def search_mail(s, cursor=None, max_results=20, **a):
    return window(select(s, a), a, cursor, max_results)


@operation
def search_mail_folders(s, targets, date_from, date_to, checkpoint=None, max_results=20, **a):
    require(targets, "Choose explicit folders")
    selected = {}
    for target in targets:
        require(target.get("folder_path") and set(target) <= {"folder_path", "store_name"},
                "Specify folder_path and optionally store_name")
        for m in select(s, dict(target, date_from=date_from, date_to=date_to, **a)):
            selected[m["entry_id"]] = m
    items = sorted(selected.values(), key=lambda m: (m["date"], m["entry_id"]))
    result = window(items, [targets, date_from, date_to, a],
                    (checkpoint or {}).get("cursor"), max_results)
    cursor = result.pop("cursor")
    return dict(**result, checkpoint={"cursor": cursor} if cursor else None)


def message(s, entry_id, store_id=None):
    require(store_id in (None, "library"), "Unknown store")
    return lookup({m["entry_id"]: m for m in s["mail"]}, entry_id)


@operation
def read_mail(s, entry_id, store_id=None, include_attachment_names=True):
    item = message(s, entry_id, store_id).copy()
    if not include_attachment_names:
        item.pop("attachments")
    return dict(message=item)


@operation
def read_thread(s, entry_id, store_id=None, cursor=None, max_messages=20, body_chars=4000):
    thread = message(s, entry_id, store_id)["thread"]
    limit = positive(body_chars, 100000)
    items = [dict(m, body=m["body"][:limit], truncated=len(m["body"]) > limit)
             for m in s["mail"] if m["thread"] == thread]
    return window(items, [thread, limit], cursor, max_messages)


def names(s, entry_id, filename, store_id):
    available = message(s, entry_id, store_id)["attachments"]
    require(available and (not filename or filename in available), "Attachment missing")
    return [filename] if filename else available


@operation
def read_attachment(s, entry_id, filename=None, store_id=None, max_chars=None, pages=None,
                    review_offset=0, review_limit=1000):
    require(pages in (None, "", "1"), "Text fixtures have one page")
    name = names(s, entry_id, filename, store_id)[0]
    content = s["files"][name]
    require(0 <= review_offset <= len(content), "Offset out of range")
    end = review_offset + positive(max_chars if max_chars is not None else review_limit, 100000)
    return dict(filename=name, text=content[review_offset:end],
                next_offset=end if end < len(content) else None)


@operation(write=True)
def save_attachments(s, entry_id, filename=None, store_id=None, dest_dir=None, ingest=False, **a):
    require(dest_dir in (None, "fixtures"), "Destination must be virtual")
    saved = []
    for name in names(s, entry_id, filename, store_id):
        result = dict(saved_path=name, sha256=sha256(s["files"][name].encode()).hexdigest())
        s.setdefault("saved", set()).add(name)
        if ingest:
            result.update(ingest_document(s, name, family=a.get("family"), project=a.get("project", "library")))
        saved.append(result)
    return dict(virtual=True, items=saved)


@operation
def contact_profile(s, email, **a):
    known = [m for m in s["mail"] if m["sender"] == email]
    return dict(email=email, messages=len(known), known=bool(known), authority="unverified")


def attach(s, draft, files):
    for name in files or []:
        lookup(s["files"], name)
        if name not in draft["attachments"]:
            draft["attachments"].append(name)
    draft["attachment_status"] = "verified" if draft["attachments"] else "none"
    return dict(draft=draft)


@operation(write=True)
def create_draft(s, to, subject, body, cc=None, request_id=None, attachments=None):
    for address in [to, cc]:
        if address:
            require(address in {m["sender"] for m in s["mail"]}, "Use a fixture address")
    key = digest([to, subject, body, cc, attachments])
    for d in s["drafts"].values():
        if request_id and d["request_id"] == request_id:
            require(d["key"] == key, "Request ID already used for a different draft")
            return dict(draft=d, duplicate=True)
    i = len(s["drafts"]) + 1
    draft = dict(draft_id=i, to=to, cc=cc, subject=subject, body=body, status="draft",
                 key=key, attachments=[], request_id=request_id)
    s["drafts"][i] = draft
    return dict(**attach(s, draft, attachments), duplicate=False)


@operation(write=True)
def create_draft_reply(s, entry_id, body, store_id=None, include_original=False, reply_all=False, **a):
    require(not reply_all, "The fixture supports single-recipient replies")
    m = message(s, entry_id, store_id)
    if include_original:
        body += "\n\n> " + m["body"]
    subject = m["subject"]
    if not subject.lower().startswith("re:"):
        subject = "Re: " + subject
    result = create_draft(s, m["sender"], subject, body, **a)
    draft = result["draft"]
    require(not result["duplicate"] or draft.get("reply_to") == entry_id, "Reply mismatch")
    draft["reply_to"] = entry_id
    return result


@operation(write=True)
def add_draft_attachments(s, draft_db_id, attachments):
    return attach(s, lookup(s["drafts"], draft_db_id), attachments)


@operation(write=True)
def review_draft_outcome(s, draft_id, change_kind, note, memory_ids=None):
    lookup(s["drafts"], draft_id)
    for i in memory_ids or []:
        lookup(s["memories"], i)
    entry = dict(draft_id=draft_id, change_kind=change_kind, note=note, memory_ids=memory_ids)
    s["outcomes"].append(entry)
    return {"recorded": entry}


@operation
def draft_outcomes(s, draft_db_id=None, days=30, **a):
    positive(days)
    return dict(items=[r for r in s["outcomes"] if draft_db_id in (None, r["draft_id"])])
