import json
import os
import sys

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
WG = os.path.join(ROOT, "res", "data", "deadmeridian", "worldgen")
NBT = os.path.join(ROOT, "res", "data", "deadmeridian", "structure")


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def main(out):
    sets = {}
    rows = []
    for name in sorted(os.listdir(os.path.join(WG, "structure_set"))):
        data = load(os.path.join(WG, "structure_set", name))
        p = data["placement"]
        sid = name[:-5]
        extra = []
        for key in ("spacing", "separation", "min_distance", "max_distance"):
            if key in p:
                extra.append(f"{key} {p[key]}")
        rows.append(f"| `{sid}` | `{p['type']}` | {', '.join(extra) or '-'} |")
        for s in data["structures"]:
            sets[s["structure"].split(":")[1]] = (sid, s.get("weight", 1))
    lines = [
        "# Dead Meridian – Yapı Kaydı",
        "",
        "Bu dosya `python3 tools/structure_registry.py` ile yapı JSON'larından üretilir; elle düzenleme. Çelişkide JSON esastır.",
        "Kavramlar: **NBT** fiziksel parça, **yapı** `worldgen/structure/*.json`, **set** `worldgen/structure_set/*.json`. Dağılım kuralları: `STRUCTURE_DISTRIBUTION_STANDARDS.md`.",
        "",
        "## Setler",
        "| Set | Yerleşim | Ayar (chunk) |",
        "|---|---|---|",
        *rows,
        "",
        "## Yapılar",
        "| Yapı | Set / ağırlık | Tür | Aile | Kategori | Nadirlik | Extent (yüzey) | Nüfus | Diğer |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for name in sorted(os.listdir(os.path.join(WG, "structure"))):
        d = load(os.path.join(WG, "structure", name))
        sid = name[:-5]
        dist = d.get("distribution", {})
        pop = d.get("population", {})
        s, w = sets.get(sid, ("-", "-"))
        ext = str(dist.get("extent", "-"))
        if "surface_extent" in dist:
            ext += f" ({dist['surface_extent']})"
        people = f"{pop['min']}–{pop['max']}" if "min" in pop else "-"
        other = []
        for key in ("radiation", "terrain", "loot", "loot_budget", "family_spacing", "cost"):
            if key in dist:
                other.append(f"{key} {dist[key]}")
        if dist.get("story"):
            other.append("story")
        if dist.get("exempt"):
            other.append("exempt " + "/".join(dist["exempt"]))
        if d["type"].endswith(":city"):
            other.append("şehir planı, kod `world/city/`")
        if "size" in d:
            other.append(f"size {d['size']}")
        lines.append(f"| `{sid}` | {s} {w} | `{d['type'].split(':')[1]}` | {dist.get('family', '-')} | {dist.get('category', '-')} | {dist.get('rarity', '-')} | {ext} | {people} | {', '.join(other)} |")
    count = {}
    for base, _, files in os.walk(NBT):
        n = sum(1 for f in files if f.endswith(".nbt"))
        if n:
            top = os.path.relpath(base, NBT).split(os.sep)[0]
            top = "kök" if top == "." else top
            count[top] = count.get(top, 0) + n
    lines += ["", f"## NBT parçaları ({sum(count.values())})", ", ".join(f"{k} {v}" for k, v in sorted(count.items())), ""]
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "STRUCTURE_REGISTRY.md"))
