import re, sys
FILES = [
 ("deadmeridian-profile.toml","Ana mod","COMMON","src/com/eygarxion/deadmeridian/world/GameProfile.java"),
 ("deadmeridian-population.toml","Ana mod","COMMON","src/com/eygarxion/deadmeridian/world/population/PopulationConfig.java"),
 ("deadmeridian-structures.toml","Ana mod","COMMON","src/com/eygarxion/deadmeridian/world/structure/StructureConfig.java"),
 ("deadmeridian-loot.toml","Ana mod","COMMON","src/com/eygarxion/deadmeridian/skill/LootConfig.java"),
 ("deadmeridian-raids.toml","Ana mod","COMMON","src/com/eygarxion/deadmeridian/world/raid/RaidConfig.java"),
 ("deadmeridian-progression.toml","Ana mod","COMMON","src/com/eygarxion/deadmeridian/world/ProgressionConfig.java"),
 ("deadmeridian-status.toml","Ana mod","COMMON","src/com/eygarxion/deadmeridian/world/StatusConfig.java"),
 ("deadmeridian-noise.toml","Ana mod","COMMON","src/com/eygarxion/deadmeridian/world/NoiseConfig.java"),
 ("deadmeridian-client.toml","Ana mod","CLIENT","src/com/eygarxion/deadmeridian/client/menu/MenuConfig.java"),
 ("deadmeridian-airdrop.toml","Ana mod","COMMON","src/com/eygarxion/deadmeridian/world/AirdropConfig.java"),
 ("deadmeridian-effects-client.toml","Ana mod","CLIENT","src/com/eygarxion/deadmeridian/client/feel/FeelConfig.java"),
]
APPROVED = {"bleed_min_seconds","bleed_max_seconds","bleed_interval_seconds","bleed_damage","first_aid_heal","painkiller_seconds","energy_seconds","stench_seconds","iodine_seconds","iodine_intake","profile"}
pat = re.compile(r'(?:\.comment\((?P<c>(?:"(?:[^"\\]|\\.)*"\s*,?\s*)+)\))?\s*\.?(?P<k>defineInRange|defineList|defineListAllowEmpty|define|defineEnum)\(\s*"(?P<n>[a-z_0-9]+)"\s*,\s*(?P<a>[^;]*?)\)\s*;', re.S)
out = ["# CONFIG_REFERENCE","","Otomatik üretildi: `python3 tools/gen_config_doc.py`. Dosyalar `config/` klasöründe; elle düzenlenir.","",
"Etki zamanı: COMMON dosyalar NeoForge tarafından kaydedilince yeniden yüklenir; çoğu değer bir sonraki kontrolde (yeni spawn, sonraki loot, sonraki baskın) devreye girer. Doğmuş zombiler profil çarpanını yeniden yüklenince alır. CLIENT dosyalar hemen etkilidir.","",
"Bozuk/eski dosya: NeoForge geçersiz veya aralık dışı anahtarı varsayılana çeker, dosyayı düzeltir ve logda `Incorrect key`/`Configuration file ... is not correct. Correcting` yazar. Eksik anahtar varsayılanla eklenir; bilinmeyen anahtar silinir. Çakışan sınırlar (`bleed_min > bleed_max`, `start_density > max_density`) logda `Dead Meridian:` uyarısıyla bildirilir; kanama süresi otomatik yer değiştirir.","",
"Onay: **Onaylı** = Efe testte veya mesajda onayladı. **Varsayılan** = tasarım değeri, ayrıca onaylanmadı.",""]
for fname, owner, side, path in FILES:
    src = open(path).read()
    out += [f"## {fname}", f"Sahip: {owner} · Taraf: {side} · Kaynak: `{path}`", "", "| Anahtar | Tür | Normal varsayılan | Aralık | Onay | Açıklama |", "|---|---|---|---|---|---|"]
    for m in pat.finditer(src):
        n, kind, a = m.group('n'), m.group('k'), " ".join(m.group('a').split())
        c = " ".join(re.findall(r'"((?:[^"\\]|\\.)*)"', m.group('c') or "")).replace("|","/")
        if kind == "defineInRange":
            parts = [p.strip() for p in a.split(",")]
            default, rng = parts[0], (f"{parts[1]} – {parts[2]}".rstrip(")") if len(parts) > 2 else "")
            if not re.match(r"^-?[0-9.]+[FfDdL]?$", default):
                default = "kod içi (kategori/aile başına)"
            typ = "ondalık" if "." in parts[1] else "tam sayı"
        elif kind.startswith("defineList"):
            default, rng, typ = a.split(", ")[0][:60], "liste", "liste"
        else:
            default = a.split(",")[0].strip()
            typ = "açık/kapalı" if default in ("true","false") else "metin"
            rng = "true/false" if typ == "açık/kapalı" else ("easy/normal/hard/custom" if n == "profile" else "")
        out.append(f"| `{n}` | {typ} | `{default}` | {rng} | {'Onaylı' if n in APPROVED else 'Varsayılan'} | {c} |")
    for m in re.finditer(r'(doubleList|intList)\(b, "([a-z_]+)", "((?:[^"\\]|\\.)*)"', src):
        out.append(f"| `{m.group(2)}` | {'ondalık' if m.group(1)=='doubleList' else 'tam sayı'} listesi | kademe başına liste (kodda `DEFAULT_TIERS`) | {'0 – 1' if 'chance' in m.group(2) or m.group(2)=='specials' else 'liste'} | Varsayılan | {m.group(3)} |")
    for zone_line in re.findall(r'String\[\] (\w+) = \{([^}]*)\}', src):
        names = re.findall(r'"([a-z]+)"', zone_line[1])
        for z in names:
            for suf, desc in (("_residents","Bu bölgedeki parsel başına zombi."),("_camps","Bu bölgedeki parselde haydut kampı şansı.")):
                if z + '" + ' in src or 'zones[i] + "' + suf + '"' in src:
                    out.append(f"| `{z}{suf}` | ondalık | kod içi | {'0.0 – 20.0' if suf=='_residents' else '0.0 – 1.0'} | Varsayılan | {desc} |")
    if 'regionMultipliers' in src:
        for z in ("dense","normal","rural","wilderness"):
            out.append(f"| `{z}` | ondalık | kod içi | 0.0 – 4.0 | Varsayılan | Bu bölge türünde yapı yoğunluğu ve bütçe çarpanı (bölgeler arası yumuşak geçiş). |")
    out.append("")
out += open("tools/config_doc_tail.md").read().splitlines()
open("CONFIG_REFERENCE.md","w").write("\n".join(out)+"\n")
print(sum(1 for l in out if l.startswith("| `")))
