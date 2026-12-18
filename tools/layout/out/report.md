# Structure distribution analysis (candidate level)
Area: 16000 x 16000 blocks around 0,0. Biome, slope, water and jigsaw checks are NOT simulated: these are planned candidates, not generated structures.
Settings: built-in defaults (same as the default config).

## Seed 1
Evaluated 10834 candidates in 532 ms (0.049 ms per candidate, cold cache).
Verdicts: {PLANNED=1222, DENSITY=4224, REGION=472, OVERLAP=1261, FAMILY=2457, PROXIMITY=489, BUDGET=709}
- boss: {PLANNED=95, DENSITY=123, OVERLAP=8, FAMILY=285, PROXIMITY=64, BUDGET=12}
- large: {PLANNED=246, DENSITY=2122, REGION=180, OVERLAP=303, FAMILY=731, PROXIMITY=395, BUDGET=51}
- medium: {PLANNED=389, DENSITY=1399, REGION=81, OVERLAP=445, FAMILY=1048, BUDGET=221}
- safe_zone: {PLANNED=23, DENSITY=61, OVERLAP=14, FAMILY=118, PROXIMITY=30, BUDGET=1}
- small: {PLANNED=469, DENSITY=519, REGION=211, OVERLAP=491, FAMILY=275, BUDGET=424}

### New system
Total 1223 structures, 4.78 per km². By category: {boss=95, large=246, medium=389, safe_zone=23, small=469, story=1}
By family: {black_site=17, burn_pit=18, fairground=11, gas_station=178, hatchery=19, hospital=47, house=469, military_base=45, nuclear_facility=14, prison=38, professor_zone=1, quarantine_outpost=16, radio_tower=108, research_facility=29, safe_zone=23, school=103, scrapyard=56, waste_depot=31}
Nearest structure (centre distance): mean 286, median 272, p10 192, p90 395, min 144, max 881
Nearest same-family structure (min / median):
- black_site: 2026 / 2256
- burn_pit: 2196 / 3422
- fairground: 3672 / 4087
- gas_station: 702 / 842
- hatchery: 1975 / 2400
- hospital: 1616 / 1799
- house: 260 / 365
- military_base: 1434 / 1767
- nuclear_facility: 3016 / 3312
- prison: 1600 / 1994
- quarantine_outpost: 2154 / 2634
- radio_tower: 912 / 1114
- research_facility: 1809 / 2042
- safe_zone: 2424 / 2840
- school: 903 / 1038
- scrapyard: 1414 / 1705
- waste_depot: 1612 / 2182
Possible footprint overlaps (if both generated at candidate centre): 0
Smallest edge gap between two large/boss/safe-zone/story structures: 167
View windows (radius 256) with 3+ medium-or-bigger structures: 0.42%, with 4+: 0.00%
Distance from any point to the nearest structure: mean 217, median 200, p10 82, p90 376, min 11, max 849
Area farther than 500 blocks from any structure: 2.9%, farther than 1000: 0.0%
Routes (8 directions, 6000 blocks, seen within 160 blocks): encounters/longest gap = 0:11/1256 1:12/1438 2:9/1556 3:12/1341 4:7/2135 5:14/940 6:13/1186 7:8/1303 
Route averages: 1.8 structures per km, longest gap avg 1395 max 2135, longest chain of structures <250 blocks apart avg 2.3, same family twice in a row 1.9 per route

### Old system (same seed, previous structure sets)
Total 5591 structures, 21.84 per km². By category: {boss=621, large=1994, medium=1708, safe_zone=168, small=1099, story=1}
By family: {black_site=87, burn_pit=96, gas_station=690, hatchery=79, hospital=325, house=1099, military_base=232, nuclear_facility=273, prison=364, professor_zone=1, quarantine_outpost=86, radio_tower=462, research_facility=252, safe_zone=168, school=556, scrapyard=456, waste_depot=365}
Nearest structure (centre distance): mean 169, median 177, p10 107, p90 209, min 16, max 245
Nearest same-family structure (min / median):
- black_site: 308 / 897
- burn_pit: 358 / 800
- gas_station: 160 / 295
- hatchery: 424 / 929
- hospital: 161 / 481
- house: 160 / 245
- military_base: 167 / 515
- nuclear_facility: 274 / 606
- prison: 161 / 449
- quarantine_outpost: 276 / 852
- radio_tower: 160 / 340
- research_facility: 176 / 517
- safe_zone: 578 / 917
- school: 160 / 317
- scrapyard: 161 / 363
- waste_depot: 177 / 464
Possible footprint overlaps (if both generated at candidate centre): 495
Smallest edge gap between two large/boss/safe-zone/story structures: 0
View windows (radius 256) with 3+ medium-or-bigger structures: 85.68%, with 4+: 56.50%
Distance from any point to the nearest structure: mean 85, median 88, p10 41, p90 126, min 11, max 204
Area farther than 500 blocks from any structure: 0.0%, farther than 1000: 0.0%
Routes (8 directions, 6000 blocks, seen within 160 blocks): encounters/longest gap = 0:53/260 1:58/256 2:54/279 3:51/212 4:54/229 5:57/283 6:49/255 7:49/291 
Route averages: 8.9 structures per km, longest gap avg 258 max 291, longest chain of structures <250 blocks apart avg 38.9, same family twice in a row 3.6 per route

Order independence (3 shuffled orders + 8 threads, 1580 cells): identical results
Story/boss reachability from spawn (nearest planned candidate, blocks): black_site=1843 burn_pit=1753 fairground=2236 hatchery=755 nuclear_facility=2637 professor_zone=1171 quarantine_outpost=584 

## Seed 42
Evaluated 10837 candidates in 484 ms (0.045 ms per candidate, cold cache).
Verdicts: {PLANNED=1112, DENSITY=4863, REGION=470, OVERLAP=1133, FAMILY=2152, PROXIMITY=366, BUDGET=741}
- boss: {PLANNED=91, DENSITY=158, OVERLAP=21, FAMILY=264, PROXIMITY=40, BUDGET=14}
- large: {PLANNED=222, DENSITY=2341, REGION=124, OVERLAP=260, FAMILY=693, PROXIMITY=307, BUDGET=112}
- medium: {PLANNED=367, DENSITY=1640, REGION=83, OVERLAP=390, FAMILY=853, BUDGET=224}
- safe_zone: {PLANNED=24, DENSITY=89, OVERLAP=13, FAMILY=104, PROXIMITY=19}
- small: {PLANNED=408, DENSITY=635, REGION=263, OVERLAP=449, FAMILY=238, BUDGET=391}

### New system
Total 1113 structures, 4.35 per km². By category: {boss=91, large=222, medium=367, safe_zone=24, small=408, story=1}
By family: {black_site=15, burn_pit=14, fairground=12, gas_station=157, hatchery=20, hospital=37, house=408, military_base=35, nuclear_facility=15, prison=36, professor_zone=1, quarantine_outpost=15, radio_tower=107, research_facility=33, safe_zone=24, school=103, scrapyard=41, waste_depot=40}
Nearest structure (centre distance): mean 292, median 272, p10 179, p90 420, min 144, max 874
Nearest same-family structure (min / median):
- black_site: 2549 / 3521
- burn_pit: 2629 / 3270
- fairground: 3607 / 4763
- gas_station: 701 / 819
- hatchery: 2062 / 2389
- hospital: 1616 / 1811
- house: 260 / 396
- military_base: 1427 / 1990
- nuclear_facility: 3017 / 3582
- prison: 1606 / 2099
- quarantine_outpost: 2320 / 2592
- radio_tower: 901 / 1087
- research_facility: 1801 / 2061
- safe_zone: 2446 / 2852
- school: 902 / 1098
- scrapyard: 1411 / 1716
- waste_depot: 1630 / 1963
Possible footprint overlaps (if both generated at candidate centre): 0
Smallest edge gap between two large/boss/safe-zone/story structures: 151
View windows (radius 256) with 3+ medium-or-bigger structures: 0.41%, with 4+: 0.01%
Distance from any point to the nearest structure: mean 235, median 213, p10 88, p90 409, min 11, max 1357
Area farther than 500 blocks from any structure: 5.0%, farther than 1000: 0.1%
Routes (8 directions, 6000 blocks, seen within 160 blocks): encounters/longest gap = 0:14/887 1:12/781 2:12/1802 3:9/1907 4:13/949 5:9/1612 6:8/1559 7:16/1241 
Route averages: 1.9 structures per km, longest gap avg 1342 max 1907, longest chain of structures <250 blocks apart avg 2.3, same family twice in a row 1.5 per route

### Old system (same seed, previous structure sets)
Total 5594 structures, 21.85 per km². By category: {boss=627, large=1948, medium=1714, safe_zone=171, small=1133, story=1}
By family: {black_site=86, burn_pit=106, gas_station=681, hatchery=90, hospital=301, house=1133, military_base=202, nuclear_facility=263, prison=361, professor_zone=1, quarantine_outpost=82, radio_tower=457, research_facility=244, safe_zone=171, school=576, scrapyard=468, waste_depot=372}
Nearest structure (centre distance): mean 168, median 177, p10 107, p90 209, min 32, max 245
Nearest same-family structure (min / median):
- black_site: 411 / 834
- burn_pit: 336 / 843
- gas_station: 160 / 298
- hatchery: 339 / 815
- hospital: 192 / 466
- house: 160 / 245
- military_base: 163 / 480
- nuclear_facility: 326 / 611
- prison: 160 / 448
- quarantine_outpost: 390 / 770
- radio_tower: 161 / 432
- research_facility: 167 / 530
- safe_zone: 546 / 921
- school: 161 / 306
- scrapyard: 160 / 374
- waste_depot: 160 / 453
Possible footprint overlaps (if both generated at candidate centre): 512
Smallest edge gap between two large/boss/safe-zone/story structures: 0
View windows (radius 256) with 3+ medium-or-bigger structures: 84.56%, with 4+: 55.50%
Distance from any point to the nearest structure: mean 85, median 88, p10 41, p90 126, min 11, max 192
Area farther than 500 blocks from any structure: 0.0%, farther than 1000: 0.0%
Routes (8 directions, 6000 blocks, seen within 160 blocks): encounters/longest gap = 0:48/294 1:53/249 2:50/290 3:55/332 4:49/280 5:52/255 6:51/249 7:55/247 
Route averages: 8.6 structures per km, longest gap avg 275 max 332, longest chain of structures <250 blocks apart avg 36.4, same family twice in a row 3.4 per route

Order independence (3 shuffled orders + 8 threads, 1580 cells): identical results
Story/boss reachability from spawn (nearest planned candidate, blocks): black_site=1686 burn_pit=2138 fairground=375 hatchery=1605 nuclear_facility=2311 professor_zone=904 quarantine_outpost=1620 

## Seed 20261205
Evaluated 10828 candidates in 203 ms (0.019 ms per candidate, cold cache).
Verdicts: {PLANNED=1195, DENSITY=4300, REGION=492, OVERLAP=1234, FAMILY=2474, PROXIMITY=479, BUDGET=654}
- boss: {PLANNED=100, DENSITY=126, OVERLAP=16, FAMILY=269, PROXIMITY=47, BUDGET=22}
- large: {PLANNED=227, DENSITY=2168, REGION=202, OVERLAP=280, FAMILY=746, PROXIMITY=404, BUDGET=82}
- medium: {PLANNED=377, DENSITY=1382, REGION=68, OVERLAP=419, FAMILY=1091, BUDGET=201}
- safe_zone: {PLANNED=24, DENSITY=73, OVERLAP=10, FAMILY=111, PROXIMITY=28, BUDGET=2}
- small: {PLANNED=467, DENSITY=551, REGION=222, OVERLAP=509, FAMILY=257, BUDGET=347}

### New system
Total 1196 structures, 4.67 per km². By category: {boss=100, large=227, medium=377, safe_zone=24, small=467, story=1}
By family: {black_site=18, burn_pit=16, fairground=12, gas_station=174, hatchery=18, hospital=36, house=467, military_base=45, nuclear_facility=16, prison=38, professor_zone=1, quarantine_outpost=20, radio_tower=106, research_facility=27, safe_zone=24, school=97, scrapyard=52, waste_depot=29}
Nearest structure (centre distance): mean 285, median 266, p10 179, p90 403, min 144, max 1114
Nearest same-family structure (min / median):
- black_site: 2152 / 3073
- burn_pit: 2086 / 2655
- fairground: 3450 / 3765
- gas_station: 701 / 832
- hatchery: 2025 / 2365
- hospital: 1603 / 1859
- house: 260 / 369
- military_base: 1403 / 1748
- nuclear_facility: 3021 / 3747
- prison: 1616 / 1964
- quarantine_outpost: 2116 / 2667
- radio_tower: 904 / 1047
- research_facility: 1840 / 2175
- safe_zone: 2423 / 2635
- school: 903 / 1113
- scrapyard: 1410 / 1673
- waste_depot: 1783 / 2182
Possible footprint overlaps (if both generated at candidate centre): 0
Smallest edge gap between two large/boss/safe-zone/story structures: 136
View windows (radius 256) with 3+ medium-or-bigger structures: 0.43%, with 4+: 0.01%
Distance from any point to the nearest structure: mean 226, median 204, p10 82, p90 397, min 11, max 1090
Area farther than 500 blocks from any structure: 4.5%, farther than 1000: 0.0%
Routes (8 directions, 6000 blocks, seen within 160 blocks): encounters/longest gap = 0:14/972 1:7/1526 2:12/1267 3:15/897 4:13/1019 5:9/1539 6:10/2015 7:16/926 
Route averages: 2.0 structures per km, longest gap avg 1270 max 2015, longest chain of structures <250 blocks apart avg 3.0, same family twice in a row 1.1 per route

### Old system (same seed, previous structure sets)
Total 5620 structures, 21.95 per km². By category: {boss=618, large=2005, medium=1677, safe_zone=170, small=1149, story=1}
By family: {black_site=82, burn_pit=96, gas_station=663, hatchery=80, hospital=359, house=1149, military_base=249, nuclear_facility=271, prison=365, professor_zone=1, quarantine_outpost=89, radio_tower=469, research_facility=234, safe_zone=170, school=545, scrapyard=430, waste_depot=368}
Nearest structure (centre distance): mean 168, median 177, p10 102, p90 209, min 16, max 272
Nearest same-family structure (min / median):
- black_site: 353 / 924
- burn_pit: 319 / 855
- gas_station: 161 / 298
- hatchery: 471 / 852
- hospital: 161 / 448
- house: 160 / 248
- military_base: 167 / 506
- nuclear_facility: 294 / 595
- prison: 161 / 445
- quarantine_outpost: 322 / 727
- radio_tower: 160 / 351
- research_facility: 195 / 508
- safe_zone: 578 / 942
- school: 160 / 328
- scrapyard: 160 / 400
- waste_depot: 160 / 458
Possible footprint overlaps (if both generated at candidate centre): 558
Smallest edge gap between two large/boss/safe-zone/story structures: 0
View windows (radius 256) with 3+ medium-or-bigger structures: 85.02%, with 4+: 55.42%
Distance from any point to the nearest structure: mean 85, median 88, p10 41, p90 126, min 11, max 176
Area farther than 500 blocks from any structure: 0.0%, farther than 1000: 0.0%
Routes (8 directions, 6000 blocks, seen within 160 blocks): encounters/longest gap = 0:54/255 1:55/256 2:53/266 3:51/247 4:51/266 5:50/247 6:50/270 7:54/233 
Route averages: 8.7 structures per km, longest gap avg 255 max 270, longest chain of structures <250 blocks apart avg 41.0, same family twice in a row 3.1 per route

Order independence (3 shuffled orders + 8 threads, 1580 cells): identical results
Story/boss reachability from spawn (nearest planned candidate, blocks): black_site=3194 burn_pit=1720 fairground=2671 hatchery=973 nuclear_facility=1611 professor_zone=931 quarantine_outpost=2136 

## Seed -7322517763
Evaluated 10826 candidates in 164 ms (0.015 ms per candidate, cold cache).
Verdicts: {PLANNED=1188, DENSITY=4391, REGION=438, OVERLAP=1224, FAMILY=2390, PROXIMITY=500, BUDGET=695}
- boss: {PLANNED=106, DENSITY=120, OVERLAP=13, FAMILY=281, PROXIMITY=45, BUDGET=15}
- large: {PLANNED=233, DENSITY=2174, REGION=146, OVERLAP=283, FAMILY=696, PROXIMITY=429, BUDGET=76}
- medium: {PLANNED=354, DENSITY=1470, REGION=77, OVERLAP=418, FAMILY=1009, BUDGET=235}
- safe_zone: {PLANNED=24, DENSITY=64, OVERLAP=13, FAMILY=117, PROXIMITY=26, BUDGET=2}
- small: {PLANNED=471, DENSITY=563, REGION=215, OVERLAP=497, FAMILY=287, BUDGET=367}

### New system
Total 1189 structures, 4.64 per km². By category: {boss=106, large=233, medium=354, safe_zone=24, small=471, story=1}
By family: {black_site=19, burn_pit=16, fairground=13, gas_station=166, hatchery=25, hospital=39, house=471, military_base=42, nuclear_facility=13, prison=39, professor_zone=1, quarantine_outpost=20, radio_tower=88, research_facility=32, safe_zone=24, school=100, scrapyard=47, waste_depot=34}
Nearest structure (centre distance): mean 285, median 264, p10 182, p90 405, min 144, max 931
Nearest same-family structure (min / median):
- black_site: 2000 / 2530
- burn_pit: 2238 / 2953
- fairground: 3527 / 4001
- gas_station: 703 / 889
- hatchery: 2016 / 2284
- hospital: 1610 / 1883
- house: 260 / 374
- military_base: 1463 / 1873
- nuclear_facility: 3027 / 3552
- prison: 1604 / 1873
- quarantine_outpost: 2038 / 2407
- radio_tower: 902 / 1153
- research_facility: 1887 / 2086
- safe_zone: 2422 / 2624
- school: 901 / 1045
- scrapyard: 1416 / 1732
- waste_depot: 1647 / 2019
Possible footprint overlaps (if both generated at candidate centre): 0
Smallest edge gap between two large/boss/safe-zone/story structures: 136
View windows (radius 256) with 3+ medium-or-bigger structures: 0.44%, with 4+: 0.00%
Distance from any point to the nearest structure: mean 227, median 204, p10 82, p90 400, min 11, max 891
Area farther than 500 blocks from any structure: 4.4%, farther than 1000: 0.0%
Routes (8 directions, 6000 blocks, seen within 160 blocks): encounters/longest gap = 0:8/2403 1:13/815 2:12/1065 3:14/906 4:10/1429 5:10/1564 6:12/844 7:7/3268 
Route averages: 1.8 structures per km, longest gap avg 1537 max 3268, longest chain of structures <250 blocks apart avg 2.4, same family twice in a row 1.0 per route

### Old system (same seed, previous structure sets)
Total 5620 structures, 21.95 per km². By category: {boss=621, large=1927, medium=1722, safe_zone=178, small=1171, story=1}
By family: {black_site=84, burn_pit=98, gas_station=682, hatchery=99, hospital=348, house=1171, military_base=218, nuclear_facility=249, prison=334, professor_zone=1, quarantine_outpost=91, radio_tower=416, research_facility=255, safe_zone=178, school=624, scrapyard=430, waste_depot=342}
Nearest structure (centre distance): mean 168, median 177, p10 102, p90 209, min 0, max 256
Nearest same-family structure (min / median):
- black_site: 396 / 959
- burn_pit: 372 / 850
- gas_station: 160 / 285
- hatchery: 361 / 893
- hospital: 161 / 464
- house: 160 / 242
- military_base: 160 / 480
- nuclear_facility: 301 / 609
- prison: 161 / 445
- quarantine_outpost: 371 / 855
- radio_tower: 163 / 432
- research_facility: 192 / 494
- safe_zone: 567 / 913
- school: 160 / 307
- scrapyard: 161 / 365
- waste_depot: 161 / 494
Possible footprint overlaps (if both generated at candidate centre): 471
Smallest edge gap between two large/boss/safe-zone/story structures: 0
View windows (radius 256) with 3+ medium-or-bigger structures: 84.27%, with 4+: 55.54%
Distance from any point to the nearest structure: mean 85, median 88, p10 41, p90 126, min 11, max 183
Area farther than 500 blocks from any structure: 0.0%, farther than 1000: 0.0%
Routes (8 directions, 6000 blocks, seen within 160 blocks): encounters/longest gap = 0:57/280 1:60/226 2:52/248 3:48/241 4:50/265 5:57/242 6:50/285 7:55/256 
Route averages: 8.9 structures per km, longest gap avg 255 max 285, longest chain of structures <250 blocks apart avg 43.5, same family twice in a row 4.3 per route

Order independence (3 shuffled orders + 8 threads, 1580 cells): identical results
Story/boss reachability from spawn (nearest planned candidate, blocks): black_site=2851 burn_pit=971 fairground=1802 hatchery=641 nuclear_facility=2274 professor_zone=1008 quarantine_outpost=1727 

## Seed 987654321
Evaluated 10830 candidates in 204 ms (0.019 ms per candidate, cold cache).
Verdicts: {PLANNED=1109, DENSITY=4812, REGION=460, OVERLAP=1071, FAMILY=2227, PROXIMITY=437, BUDGET=714}
- boss: {PLANNED=85, DENSITY=170, OVERLAP=9, FAMILY=255, PROXIMITY=40, BUDGET=23}
- large: {PLANNED=233, DENSITY=2266, REGION=126, OVERLAP=254, FAMILY=764, PROXIMITY=369, BUDGET=75}
- medium: {PLANNED=349, DENSITY=1653, REGION=91, OVERLAP=357, FAMILY=866, BUDGET=232}
- safe_zone: {PLANNED=24, DENSITY=74, OVERLAP=12, FAMILY=110, PROXIMITY=28}
- small: {PLANNED=418, DENSITY=649, REGION=243, OVERLAP=439, FAMILY=232, BUDGET=384}

### New system
Total 1110 structures, 4.34 per km². By category: {boss=85, large=233, medium=349, safe_zone=24, small=418, story=1}
By family: {black_site=16, burn_pit=13, fairground=10, gas_station=169, hatchery=16, hospital=36, house=418, military_base=37, nuclear_facility=11, prison=43, professor_zone=1, quarantine_outpost=19, radio_tower=101, research_facility=28, safe_zone=24, school=79, scrapyard=52, waste_depot=37}
Nearest structure (centre distance): mean 298, median 272, p10 187, p90 439, min 144, max 1097
Nearest same-family structure (min / median):
- black_site: 2098 / 3062
- burn_pit: 2060 / 2921
- fairground: 3423 / 3976
- gas_station: 701 / 850
- hatchery: 2001 / 2365
- hospital: 1618 / 2090
- house: 260 / 361
- military_base: 1426 / 1854
- nuclear_facility: 3620 / 3998
- prison: 1616 / 1929
- quarantine_outpost: 2057 / 2796
- radio_tower: 849 / 1082
- research_facility: 1802 / 2097
- safe_zone: 2405 / 2728
- school: 903 / 1107
- scrapyard: 1403 / 1622
- waste_depot: 861 / 1881
Possible footprint overlaps (if both generated at candidate centre): 0
Smallest edge gap between two large/boss/safe-zone/story structures: 154
View windows (radius 256) with 3+ medium-or-bigger structures: 0.30%, with 4+: 0.00%
Distance from any point to the nearest structure: mean 234, median 213, p10 88, p90 410, min 11, max 939
Area farther than 500 blocks from any structure: 4.7%, farther than 1000: 0.0%
Routes (8 directions, 6000 blocks, seen within 160 blocks): encounters/longest gap = 0:9/1944 1:7/1506 2:12/2016 3:13/879 4:10/2042 5:12/1764 6:15/836 7:10/1367 
Route averages: 1.8 structures per km, longest gap avg 1544 max 2042, longest chain of structures <250 blocks apart avg 2.4, same family twice in a row 0.6 per route

### Old system (same seed, previous structure sets)
Total 5608 structures, 21.91 per km². By category: {boss=626, large=1938, medium=1675, safe_zone=171, small=1197, story=1}
By family: {black_site=85, burn_pit=89, gas_station=642, hatchery=97, hospital=309, house=1197, military_base=268, nuclear_facility=266, prison=322, professor_zone=1, quarantine_outpost=89, radio_tower=459, research_facility=249, safe_zone=171, school=574, scrapyard=468, waste_depot=322}
Nearest structure (centre distance): mean 169, median 177, p10 107, p90 210, min 16, max 256
Nearest same-family structure (min / median):
- black_site: 430 / 840
- burn_pit: 329 / 849
- gas_station: 160 / 340
- hatchery: 330 / 742
- hospital: 176 / 494
- house: 160 / 241
- military_base: 161 / 472
- nuclear_facility: 338 / 574
- prison: 161 / 464
- quarantine_outpost: 314 / 803
- radio_tower: 160 / 432
- research_facility: 176 / 496
- safe_zone: 528 / 916
- school: 161 / 351
- scrapyard: 167 / 355
- waste_depot: 160 / 461
Possible footprint overlaps (if both generated at candidate centre): 461
Smallest edge gap between two large/boss/safe-zone/story structures: 0
View windows (radius 256) with 3+ medium-or-bigger structures: 83.96%, with 4+: 53.55%
Distance from any point to the nearest structure: mean 85, median 88, p10 41, p90 126, min 11, max 190
Area farther than 500 blocks from any structure: 0.0%, farther than 1000: 0.0%
Routes (8 directions, 6000 blocks, seen within 160 blocks): encounters/longest gap = 0:57/247 1:50/241 2:51/267 3:53/220 4:57/245 5:54/247 6:48/245 7:54/240 
Route averages: 8.8 structures per km, longest gap avg 244 max 267, longest chain of structures <250 blocks apart avg 50.0, same family twice in a row 3.3 per route

Order independence (3 shuffled orders + 8 threads, 1580 cells): identical results
Story/boss reachability from spawn (nearest planned candidate, blocks): black_site=704 burn_pit=2173 fairground=1536 hatchery=1271 nuclear_facility=1921 professor_zone=1048 quarantine_outpost=2100 

## Averages over all seeds
| Metric | Old | New |
|---|---|---|
| area >1000 blocks from a structure (%) | 0.0 | 0.0 |
| area >500 blocks from a structure (%) | 0.0 | 4.3 |
| closest same-family pair (blocks) | 160.0 | 260.5 |
| footprint overlaps | 499.4 | 0.0 |
| largest empty distance p99 (blocks) | 153.9 | 651.0 |
| nearest structure median (blocks) | 176.7 | 269.5 |
| nearest structure p10 (blocks) | 105.4 | 183.8 |
| route chain <250 apart avg | 42.0 | 2.5 |
| route longest gap avg (blocks) | 257.4 | 1417.6 |
| route same family in a row | 3.5 | 1.2 |
| route structures per km | 8.8 | 1.9 |
| smallest large-large edge gap (blocks) | 0.0 | 148.8 |
| structures per km² | 21.9 | 4.6 |
| view windows with 3+ medium+ (%) | 84.7 | 0.4 |
| view windows with 4+ medium+ (%) | 55.3 | 0.0 |
