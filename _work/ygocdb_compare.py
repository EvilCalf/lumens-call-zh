"""How ygocdb (cn_name, text.desc) compares with the MyCard database the patch uses (zh-cards.cdb)."""
import io, json, re, sqlite3, sys

ROOT = r"d:\Games\lumens-call\zh-patch"
db = json.load(open(ROOT + r"\_work\ygocdb\cards.json", encoding="utf-8"))
z = sqlite3.connect(ROOT + r"\data\zh-cards.cdb")
my = {r[0]: (r[1], r[2]) for r in z.execute("select id, name, desc from texts")}
out = io.open(ROOT + r"\_work\ygocdb_compare.txt", "w", encoding="utf-8")
same_name = diff_name = missing = same_desc = 0
diffs = []
for c in db.values():
    cid, cn = c.get("id"), (c.get("cn_name") or "").strip()
    if cid not in my:
        missing += 1
        continue
    mname, mdesc = my[cid]
    if cn == mname:
        same_name += 1
    else:
        diff_name += 1
        diffs.append((c.get("en_name"), mname, cn, c.get("sc_name"), c.get("md_name")))
    d = (c.get("text") or {}).get("desc", "")
    if re.sub(r"\s", "", d) and re.sub(r"\s", "", d) in re.sub(r"\s", "", mdesc or ""):
        same_desc += 1
print("ygocdb", len(db), "in mycard", same_name + diff_name, "same name", same_name, "diff", diff_name,
      "not in mycard", missing, "desc same", same_desc)
for row in diffs:
    out.write("\t".join(x or "" for x in row) + "\n")
k = next(iter(db))
print(json.dumps(db[k], ensure_ascii=False)[:800])
