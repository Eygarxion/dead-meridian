# Loot analizi (simülasyon, aday düzeyi)

Her tablo 3000 kez gerçek tablo mantığıyla (pool, ağırlık, random_chance, set_count, ScarceLoot, ExtraLoot) simüle edildi. Oyun içi test değildir.

## Tablo başına (bonussuz / %30 yetenek bonusu)

| Tablo | Boş | Ort. eşya | Kategoriler (bonussuz) | Ort. eşya %30 bonus |
|---|---|---|---|---|
| chests/boat | 0% | 3.9 | crafting 1.3, food 0.7, other 0.7, utility 0.7, medical 0.3, drink 0.1, weapon 0.1 | 4.8 |
| chests/boss_arena | 0% | 6.8 | medical 2.2, crafting 1.7, weapon 1.3, food 1.2, drink 0.4 | 8.1 |
| chests/cargo_container | 0% | 6.8 | crafting 3.5, food 1.1, other 1.1, utility 0.6, medical 0.3, drink 0.2, weapon 0.1 | 8.0 |
| chests/cargo_ship | 0% | 4.2 | other 1.1, utility 0.9, food 0.8, crafting 0.7, medical 0.5, drink 0.1 | 5.1 |
| chests/city | 1% | 2.2 | crafting 1.0, utility 0.6, food 0.2, weapon 0.1, medical 0.1, drink 0.0, special 0.0 | 2.7 |
| chests/city_police | 12% | 1.2 | equipment 0.5, weapon 0.4, medical 0.2, other 0.1 | 1.5 |
| chests/city_store | 2% | 2.2 | food 0.7, utility 0.6, crafting 0.6, drink 0.1, medical 0.1 | 2.7 |
| chests/classified | 0% | 8.5 | crafting 7.5, story 1.0 | 10.0 |
| chests/classified_chance | 0% | 3.5 | crafting 3.0, story 0.5 | 4.2 |
| chests/gas_station | 0% | 2.4 | crafting 0.9, weapon 0.7, food 0.4, utility 0.3, drink 0.1, special 0.0 | 3.0 |
| chests/hospital | 0% | 1.9 | crafting 1.2, medical 0.5, food 0.2, drink 0.1, special 0.0 | 2.4 |
| chests/hospital_rare | 0% | 1.6 | medical 1.1, radiation 0.4, special 0.1 | 2.0 |
| chests/house | 1% | 2.0 | utility 0.7, food 0.5, crafting 0.5, weapon 0.1, medical 0.1, drink 0.0, special 0.0 | 2.6 |
| chests/life_raft | 0% | 3.0 | food 1.6, medical 0.4, utility 0.3, crafting 0.2, weapon 0.2, drink 0.1, other 0.1 | 3.9 |
| chests/military_armory | 0% | 2.4 | weapon 2.0, medical 0.4 | 2.9 |
| chests/military_base | 10% | 1.2 | equipment 0.5, food 0.3, weapon 0.2, medical 0.1, other 0.1, special 0.0 | 1.6 |
| chests/nuclear_facility | 0% | 2.7 | crafting 1.7, radiation 0.6, food 0.2, medical 0.2, other 0.0, drink 0.0 | 3.3 |
| chests/nuclear_lab | 0% | 2.5 | crafting 1.7, radiation 0.6, medical 0.2, other 0.1 | 3.1 |
| chests/nuclear_medical | 34% | 0.7 | food 0.3, medical 0.2, radiation 0.2, drink 0.0, other 0.0 | 0.9 |
| chests/nuclear_quarters | 0% | 2.1 | crafting 1.8, food 0.2, drink 0.0, other 0.0, story 0.0 | 2.6 |
| chests/nuclear_rare | 0% | 3.1 | radiation 1.3, other 0.7, medical 0.5, weapon 0.5, special 0.1 | 3.7 |
| chests/nuclear_storage | 0% | 2.0 | crafting 1.9, other 0.1, story 0.0 | 2.4 |
| chests/oil_rig | 0% | 6.2 | crafting 3.4, food 0.8, utility 0.6, medical 0.5, other 0.5, weapon 0.2, drink 0.1 | 7.7 |
| chests/prison | 4% | 1.5 | food 0.4, utility 0.4, crafting 0.3, weapon 0.2, medical 0.0, special 0.0 | 1.9 |
| chests/prison_armory | 0% | 3.4 | equipment 1.5, weapon 1.1, medical 0.8 | 4.3 |
| chests/radio_tower | 0% | 1.8 | crafting 1.1, utility 0.3, food 0.2, weapon 0.1, medical 0.1, drink 0.0, special 0.0 | 2.3 |
| chests/research_facility | 0% | 2.8 | crafting 1.8, radiation 0.3, food 0.2, medical 0.2, utility 0.2, drink 0.1, other 0.0, story 0.0 | 3.5 |
| chests/research_rare | 0% | 2.7 | crafting 1.0, medical 0.9, radiation 0.5, other 0.1, special 0.1, story 0.0 | 3.5 |
| chests/safe_zone_armory | 0% | 3.5 | weapon 1.3, ammo 0.9, equipment 0.5, crafting 0.5, medical 0.2, other 0.1 | 4.4 |
| chests/safe_zone_house | 0% | 4.9 | food 2.5, utility 0.9, medical 0.8, crafting 0.6, drink 0.1 | 6.1 |
| chests/safe_zone_medical | 0% | 2.2 | medical 2.0, radiation 0.2 | 2.7 |
| chests/safe_zone_supply | 0% | 7.2 | crafting 3.8, food 3.4, special 0.0 | 8.4 |
| chests/school | 0% | 3.1 | crafting 1.2, food 1.1, utility 0.5, other 0.1, weapon 0.1, medical 0.0, drink 0.0, special 0.0 | 3.8 |
| chests/scrapyard | 0% | 2.4 | crafting 1.3, utility 0.4, weapon 0.3, other 0.1, food 0.1, medical 0.1, radiation 0.0, drink 0.0 | 3.0 |
| chests/scrapyard_office | 0% | 2.1 | crafting 1.1, utility 0.5, food 0.2, radiation 0.1, medical 0.1, drink 0.0, other 0.0, special 0.0 | 2.7 |
| chests/waste_depot | 3% | 2.0 | crafting 1.3, radiation 0.4, food 0.1, medical 0.1, other 0.0, drink 0.0 | 2.4 |
| chests/waste_depot_control | 0% | 1.7 | radiation 1.1, medical 0.5, other 0.1, story 0.0 | 2.2 |
| containers/ambulance | 76% | 0.3 | medical 0.3, other 0.0 | 0.3 |
| containers/ammo_crate | 84% | 0.2 | weapon 0.2 | 0.2 |
| containers/backpack | 59% | 0.5 | food 0.2, utility 0.1, crafting 0.1, medical 0.1, drink 0.0 | 0.5 |
| containers/car | 52% | 0.9 | crafting 0.5, utility 0.3, weapon 0.1, food 0.0, other 0.0, medical 0.0, drink 0.0 | 0.9 |
| containers/dumpster | 49% | 1.0 | crafting 0.7, utility 0.3, food 0.0, weapon 0.0 | 1.0 |
| containers/filing_cabinet | 59% | 0.8 | crafting 0.6, utility 0.2, other 0.0 | 0.8 |
| containers/fridge | 55% | 0.6 | food 0.3, utility 0.1, drink 0.0, other 0.0, crafting 0.0 | 0.6 |
| containers/helicopter_wreck | 57% | 0.6 | equipment 0.2, weapon 0.2, other 0.1, food 0.1, medical 0.0 | 0.6 |
| containers/kitchen_counter | 52% | 0.6 | food 0.5, utility 0.1, weapon 0.0, crafting 0.0 | 0.6 |
| containers/lab_barrel | 68% | 0.4 | crafting 0.4, medical 0.1, radiation 0.0 | 0.4 |
| containers/locker | 59% | 0.6 | crafting 0.3, utility 0.1, equipment 0.1, weapon 0.0, medical 0.0, drink 0.0 | 0.6 |
| containers/luggage | 80% | 0.2 | crafting 0.1, utility 0.1, medical 0.0 | 0.2 |
| containers/mailbox | 68% | 0.5 | crafting 0.4, utility 0.0 | 0.5 |
| containers/medical_barrel | 82% | 0.2 | crafting 0.1, medical 0.1 | 0.2 |
| containers/military_vehicle | 56% | 0.6 | equipment 0.2, weapon 0.2, other 0.1, food 0.1, medical 0.0 | 0.6 |
| containers/police_car | 57% | 0.7 | crafting 0.3, utility 0.2, weapon 0.2, equipment 0.1, other 0.0, medical 0.0 | 0.8 |
| containers/relief | 78% | 0.2 | food 0.2, crafting 0.0, medical 0.0 | 0.2 |
| containers/storage_barrel | 59% | 0.7 | food 0.3, crafting 0.3, utility 0.1, medical 0.0, other 0.0 | 0.7 |
| containers/stove | 68% | 0.3 | food 0.2, crafting 0.1, utility 0.1 | 0.4 |
| containers/trash_bin | 56% | 0.7 | crafting 0.5, utility 0.2 | 0.7 |
| containers/trunk | 78% | 0.2 | crafting 0.2, utility 0.0 | 0.2 |
| containers/vending_machine | 68% | 0.4 | drink 0.2, food 0.2 | 0.4 |
| containers/wardrobe | 54% | 0.7 | crafting 0.4, utility 0.1, equipment 0.1 | 0.7 |
| containers/work_truck | 62% | 0.6 | crafting 0.3, weapon 0.1, other 0.1, utility 0.0 | 0.6 |

## Yapı başına (NBT konteyner sayımı × tablo beklentisi)

Çok parçalı jigsaw yapılarda (hospital, research, nuclear, scrapyard, waste_depot, city) her parça dosyası ayrı satırdır; gerçek yapı birkaç parçadan oluşur.

| Yapı/parça | Konteynerler | Ort. eşya | Tamamen boş olasılığı | Kategoriler | Değerli blok (demir eşdeğeri) |
|---|---|---|---|---|---|
| blacksite/arena | 1 | 3.1 | 0% | radiation 1.3, other 0.7, medical 0.5, weapon 0.5 | 0 |
| blacksite/b1/admin_pool | 1 | 0.5 | 59% | food 0.2, utility 0.1, crafting 0.1, medical 0.1 | 0 |
| blacksite/b1/admin_pool_b | 3 | 2.0 | 18% | crafting 1.2, utility 0.5, food 0.2, medical 0.1 | 0 |
| blacksite/b1/archive_stacks | 35 | 29.9 | 0% | crafting 22.9, utility 5.6, other 1.1, food 0.2 | 0 |
| blacksite/b1/archive_stacks_b | 23 | 20.1 | 0% | crafting 15.5, utility 3.6, other 0.7, food 0.2 | 0 |
| blacksite/b1/canteen | 8 | 4.4 | 1% | food 2.2, drink 0.7, crafting 0.7, utility 0.5 | 0 |
| blacksite/b1/canteen_b | 7 | 4.3 | 1% | food 2.6, crafting 0.7, utility 0.6, drink 0.2 | 0 |
| blacksite/b1/chem_lab | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2, other 0.1 | 0 |
| blacksite/b1/chem_lab_b | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2, other 0.1 | 0 |
| blacksite/b1/corridor_0 | 1 | 0.7 | 56% | crafting 0.5, utility 0.2 | 0 |
| blacksite/b1/corridor_3 | 1 | 0.7 | 56% | crafting 0.5, utility 0.2 | 0 |
| blacksite/b1/cryo_bank | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2, other 0.1 | 0 |
| blacksite/b1/cryo_bank_b | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2, other 0.1 | 0 |
| blacksite/b1/data_core | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2, other 0.1 | 0 |
| blacksite/b1/data_core_b | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2, other 0.1 | 0 |
| blacksite/b1/lounge | 5 | 2.6 | 9% | food 0.8, crafting 0.7, drink 0.5, utility 0.4 | 0 |
| blacksite/b1/lounge_b | 4 | 2.1 | 15% | crafting 0.6, food 0.6, drink 0.5, utility 0.3 | 0 |
| blacksite/b1/main_0 | 2 | 1.4 | 31% | crafting 1.0, utility 0.4 | 0 |
| blacksite/b1/main_1 | 2 | 1.4 | 31% | crafting 1.0, utility 0.4 | 0 |
| blacksite/b1/main_3 | 2 | 1.4 | 31% | crafting 1.0, utility 0.4 | 0 |
| blacksite/b1/manager_office | 1 | 2.1 | 0% | crafting 1.8, food 0.2, drink 0.0, other 0.0 | 0 |
| blacksite/b1/manager_office_b | 1 | 2.1 | 0% | crafting 1.8, food 0.2, drink 0.0, other 0.0 | 0 |
| blacksite/b1/open_lab | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2, other 0.1 | 0 |
| blacksite/b1/sample_vault | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2, other 0.1 | 0 |
| blacksite/b1/sample_vault_b | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2, other 0.1 | 0 |
| blacksite/b1/security_post | 3 | 2.7 | 0% | crafting 2.1, weapon 0.2, utility 0.1, equipment 0.1 | 0 |
| blacksite/b1/security_post_b | 3 | 3.2 | 0% | crafting 2.4, utility 0.2, equipment 0.2, other 0.1 | 0 |
| blacksite/b1/specimen_ring | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2, other 0.1 | 0 |
| blacksite/b1/specimen_ring_b | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2, other 0.1 | 0 |
| blacksite/b1/washroom | 3 | 1.9 | 14% | food 1.5, utility 0.2, weapon 0.1, crafting 0.1 | 0 |
| blacksite/b1/washroom_b | 3 | 1.9 | 14% | food 1.5, utility 0.2, weapon 0.1, crafting 0.1 | 0 |
| blacksite/b1/workshop | 1 | 2.0 | 0% | crafting 1.9, other 0.1, story 0.0 | 0 |
| blacksite/b1/workshop_b | 3 | 3.2 | 0% | crafting 2.4, utility 0.2, equipment 0.2, other 0.1 | 0 |
| blacksite/b2/control_deck | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2, other 0.1 | 0 |
| blacksite/b2/control_deck_b | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2, other 0.1 | 0 |
| blacksite/b2/decon | 2 | 1.2 | 35% | crafting 0.5, utility 0.2, equipment 0.2, weapon 0.1 | 0 |
| blacksite/b2/decon_b | 3 | 1.8 | 21% | crafting 0.8, utility 0.4, equipment 0.3, weapon 0.1 | 0 |
| blacksite/b2/director_lab | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2, other 0.1 | 0 |
| blacksite/b2/director_lab_b | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2, other 0.1 | 0 |
| blacksite/b2/monitor_nook | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2, other 0.1 | 0 |
| blacksite/b2/monitor_nook_b | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2, other 0.1 | 0 |
| blacksite/b2/pod_hall | 3 | 4.3 | 0% | radiation 1.3, other 0.7, medical 0.6, weapon 0.6 | 0 |
| blacksite/b2/pod_hall_b | 3 | 4.3 | 0% | radiation 1.3, other 0.7, medical 0.6, weapon 0.6 | 0 |
| blacksite/b2/ring_ward | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2, other 0.1 | 0 |
| blacksite/b2/ring_ward_b | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2, other 0.1 | 0 |
| blacksite/b2/server_core | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2, other 0.1 | 0 |
| blacksite/b2/server_core_b | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2, other 0.1 | 0 |
| blacksite/b2/specimen_vault | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2, other 0.1 | 0 |
| blacksite/b2/specimen_vault_b | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2, other 0.1 | 0 |
| blacksite/b2/test_chamber | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2, other 0.1 | 0 |
| blacksite/b2/test_chamber_b | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2, other 0.1 | 0 |
| blacksite/b2/vault | 1 | 3.1 | 0% | radiation 1.3, other 0.7, medical 0.5, weapon 0.5 | 0 |
| blacksite/b2/vault_b | 1 | 3.1 | 0% | radiation 1.3, other 0.7, medical 0.5, weapon 0.5 | 0 |
| blacksite/core | 1 | 0.7 | 56% | crafting 0.5, utility 0.2 | 0 |
| blacksite/surface | 29 | 26.7 | 0% | crafting 16.6, utility 3.5, food 3.1, equipment 0.8 | 0 |
| burn_pit/east_0 | 39 | 32.2 | 0% | crafting 20.9, utility 5.6, equipment 2.1, weapon 1.1 | 0 |
| burn_pit/east_1 | 37 | 31.4 | 0% | crafting 20.2, utility 5.3, equipment 2.0, weapon 1.1 | 0 |
| burn_pit/main | 146 | 143.6 | 0% | crafting 70.2, utility 26.8, food 13.2, medical 11.5 | 0 |
| burn_pit/south_0 | 73 | 52.2 | 0% | crafting 25.8, food 10.0, utility 8.9, equipment 2.2 | 0 |
| burn_pit/south_1 | 78 | 56.7 | 0% | crafting 26.9, utility 10.3, food 10.0, equipment 3.0 | 0 |
| burn_pit/west_0 | 17 | 15.3 | 0% | crafting 9.2, utility 3.6, weapon 0.6, equipment 0.6 | 0 |
| burn_pit/west_1 | 18 | 17.3 | 0% | crafting 11.1, utility 3.6, weapon 0.6, equipment 0.6 | 0 |
| city/core/civic_tower | 131 | 98.0 | 0% | crafting 49.9, utility 20.3, food 19.7, weapon 2.5 | 0 |
| city/core/collapsed_tower | 82 | 58.4 | 0% | crafting 28.6, food 12.9, utility 11.7, drink 1.5 | 0 |
| city/core/construction_tower | 2 | 4.3 | 0% | crafting 2.0, utility 1.3, food 0.5, weapon 0.3 | 0 |
| city/core/finance_tower | 128 | 94.1 | 0% | crafting 44.7, food 21.9, utility 18.9, weapon 2.6 | 0 |
| city/core/gutted_tower | 100 | 73.3 | 0% | crafting 37.9, utility 15.2, food 14.6, drink 1.7 | 0 |
| city/core/insurance_tower | 113 | 78.5 | 0% | crafting 40.5, food 16.1, utility 15.3, drink 1.8 | 0 |
| city/core/media_tower | 141 | 102.8 | 0% | crafting 54.3, utility 20.6, food 19.2, drink 2.7 | 0 |
| city/mid/apartments_brick | 37 | 23.7 | 0% | food 8.3, crafting 8.1, utility 4.4, equipment 1.3 | 0 |
| city/mid/apartments_concrete | 29 | 26.0 | 0% | crafting 9.0, food 6.8, utility 6.7, weapon 1.2 | 0 |
| city/mid/brick_apartments | 118 | 79.9 | 0% | food 28.5, crafting 28.3, utility 15.2, equipment 4.1 | 0 |
| city/mid/burned_building | 24 | 18.7 | 0% | crafting 8.0, utility 4.5, food 3.8, equipment 0.9 | 0 |
| city/mid/cafe | 16 | 9.8 | 0% | food 5.5, crafting 2.0, utility 1.5, weapon 0.4 | 0 |
| city/mid/church | 2 | 2.9 | 1% | crafting 1.5, utility 0.8, food 0.2, weapon 0.1 | 0 |
| city/mid/concrete_apartments | 106 | 75.1 | 0% | food 26.7, crafting 25.4, utility 15.2, equipment 3.6 | 0 |
| city/mid/corner_store | 14 | 8.8 | 0% | crafting 3.5, food 2.3, utility 1.6, drink 0.6 | 0 |
| city/mid/park | 4 | 2.9 | 10% | crafting 2.1, utility 0.8 | 0 |
| city/mid/parking_lot | 17 | 14.8 | 0% | crafting 7.7, utility 4.4, weapon 1.0, food 0.8 | 0 |
| city/mid/plaster_apartments | 84 | 62.1 | 0% | food 21.5, crafting 20.7, utility 13.4, equipment 2.4 | 0 |
| city/mid/police_station | 46 | 27.9 | 0% | crafting 9.3, food 7.2, utility 4.5, weapon 2.4 | 0 |
| city/mid/rubble_lot | 1 | 0.9 | 52% | crafting 0.5, utility 0.3, weapon 0.1, food 0.0 | 0 |
| city/mid/shops_diner | 29 | 17.5 | 0% | food 7.9, crafting 4.7, utility 2.9, drink 1.3 | 0 |
| city/mid/shops_hardware | 27 | 16.8 | 0% | crafting 6.5, food 4.5, utility 3.3, drink 1.3 | 0 |
| city/mid/shops_market | 28 | 17.1 | 0% | crafting 6.9, food 3.8, utility 3.2, drink 1.7 | 0 |
| city/mid/shops_pharmacy | 21 | 16.8 | 0% | crafting 6.3, food 4.7, utility 3.8, drink 0.7 | 0 |
| city/mid/supermarket | 45 | 30.2 | 0% | crafting 10.4, food 9.1, utility 6.0, drink 2.0 | 0 |
| city/mid/townhouse_brick | 9 | 5.6 | 0% | food 2.5, crafting 1.7, utility 1.0, equipment 0.2 | 0 |
| city/mid/townhouse_stone | 8 | 6.2 | 0% | food 3.0, utility 1.4, crafting 1.2, weapon 0.3 | 0 |
| city/outer/empty_lot | 1 | 0.9 | 52% | crafting 0.5, utility 0.3, weapon 0.1, food 0.0 | 0 |
| city/outer/gas_station | 19 | 13.9 | 0% | food 5.9, utility 3.1, crafting 3.1, drink 0.6 | 0 |
| city/outer/modern_house | 13 | 8.1 | 0% | crafting 3.0, food 2.5, utility 1.4, equipment 0.6 | 0 |
| city/outer/modern_house_dark | 13 | 11.0 | 0% | food 3.8, crafting 3.2, utility 2.5, weapon 0.5 | 0 |
| city/outer/neighborhood_park | 2 | 1.4 | 29% | crafting 0.6, food 0.5, utility 0.3, weapon 0.0 | 0 |
| city/outer/ranch_house | 13 | 11.3 | 0% | food 3.9, crafting 3.4, utility 2.7, weapon 0.6 | 0 |
| city/outer/ranch_house_siding | 12 | 8.9 | 0% | food 3.0, crafting 2.9, utility 1.9, weapon 0.4 | 0 |
| city/plaza/statue_square | 5 | 3.8 | 0% | crafting 1.7, utility 0.9, weapon 0.5, medical 0.4 | 0 |
| fairground/backlot_0 | 102 | 78.6 | 0% | crafting 37.1, utility 14.7, food 14.7, drink 3.7 | 0 |
| fairground/backlot_1 | 102 | 77.1 | 0% | crafting 36.2, utility 15.3, food 14.8, drink 3.3 | 0 |
| fairground/bigtop | 26 | 23.8 | 0% | crafting 13.0, utility 5.8, food 2.8, weapon 0.7 | 0 |
| fairground/coaster_0 | 15 | 19.0 | 0% | crafting 7.4, utility 3.1, food 2.7, medical 2.6 | 0 |
| fairground/coaster_1 | 14 | 18.3 | 0% | crafting 6.9, utility 2.9, food 2.7, medical 2.6 | 0 |
| fairground/entrance_0 | 11 | 11.1 | 0% | crafting 5.4, utility 3.2, food 1.4, weapon 0.5 | 0 |
| fairground/entrance_1 | 13 | 12.3 | 0% | crafting 5.5, utility 3.3, food 2.2, weapon 0.6 | 0 |
| fairground/parking_e_0 | 22 | 18.2 | 0% | crafting 8.6, utility 4.8, weapon 1.7, medical 0.8 | 0 |
| fairground/parking_e_1 | 22 | 17.4 | 0% | crafting 8.2, utility 4.5, weapon 1.5, medical 1.1 | 0 |
| fairground/parking_w_0 | 21 | 16.9 | 0% | crafting 8.6, utility 4.8, weapon 1.2, food 0.8 | 0 |
| fairground/parking_w_1 | 27 | 21.5 | 0% | crafting 10.9, utility 6.1, weapon 1.4, food 1.0 | 0 |
| fairground/plaza | 14 | 7.8 | 0% | crafting 2.8, food 2.6, utility 1.5, drink 0.6 | 0 |
| fairground/rides_0 | 2 | 1.4 | 31% | crafting 1.0, utility 0.4 | 0 |
| fairground/rides_1 | 2 | 1.4 | 31% | crafting 1.0, utility 0.4 | 0 |
| fairground/west_north_0 | 22 | 24.7 | 0% | crafting 7.5, food 6.9, utility 3.8, medical 2.6 | 0 |
| fairground/west_north_1 | 22 | 28.2 | 0% | crafting 8.6, food 8.2, utility 4.9, medical 2.8 | 0 |
| gas_station | 22 | 19.6 | 0% | crafting 9.0, utility 3.7, food 3.6, weapon 2.1 | 0 |
| gas_station_1 | 23 | 20.5 | 0% | crafting 9.5, utility 3.9, food 3.6, weapon 2.2 | 0 |
| gas_station_2 | 23 | 19.9 | 0% | crafting 9.1, utility 3.6, food 3.5, weapon 2.2 | 0 |
| hatchery/arena | 1 | 6.8 | 0% | medical 2.2, crafting 1.7, weapon 1.3, food 1.2 | 0 |
| hatchery/forest_ne_0 | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2, other 0.1 | 0 |
| hatchery/forest_ne_1 | 1 | 0.9 | 52% | crafting 0.5, utility 0.3, weapon 0.1, food 0.0 | 0 |
| hatchery/forest_se_0 | 3 | 3.1 | 0% | crafting 2.2, utility 0.2, food 0.2, equipment 0.1 | 0 |
| hatchery/forest_se_1 | 3 | 3.1 | 0% | crafting 2.2, utility 0.2, food 0.2, equipment 0.1 | 0 |
| hatchery/forest_sw_0 | 1 | 0.7 | 56% | crafting 0.5, utility 0.2 | 0 |
| hatchery/forest_sw_1 | 2 | 2.7 | 0% | crafting 2.4, utility 0.2, other 0.1, story 0.0 | 0 |
| hatchery/gate_0 | 6 | 4.6 | 3% | crafting 2.8, utility 1.2, weapon 0.1, equipment 0.1 | 0 |
| hatchery/gate_1 | 8 | 6.2 | 1% | crafting 3.8, utility 1.6, weapon 0.2, food 0.1 | 0 |
| hatchery/glass_e_0 | 2 | 3.9 | 0% | crafting 3.7, other 0.2, story 0.1 | 0 |
| hatchery/glass_e_1 | 5 | 9.9 | 0% | crafting 9.3, other 0.4, story 0.2 | 0 |
| hatchery/glass_w_0 | 5 | 9.9 | 0% | crafting 9.3, other 0.4, story 0.2 | 0 |
| hatchery/glass_w_1 | 5 | 9.9 | 0% | crafting 9.3, other 0.4, story 0.2 | 0 |
| hatchery/lab_0 | 41 | 36.4 | 0% | crafting 22.7, food 4.6, utility 4.4, radiation 1.2 | 0 |
| hatchery/lab_1 | 46 | 37.1 | 0% | crafting 20.1, food 6.0, utility 5.6, radiation 1.8 | 0 |
| hospital/2/core_bar | 21 | 18.4 | 0% | crafting 7.8, food 5.2, utility 3.2, drink 0.7 | 0 |
| hospital/2/core_ell | 17 | 15.8 | 0% | crafting 6.2, food 5.2, utility 2.6, drink 0.6 | 0 |
| hospital/2/core_tee | 19 | 17.2 | 0% | crafting 7.3, food 5.2, utility 3.0, drink 0.6 | 0 |
| hospital/2/neck | 2 | 1.4 | 31% | crafting 1.0, utility 0.4 | 0 |
| hospital/2/seg_end | 1 | 0.7 | 56% | crafting 0.5, utility 0.2 | 0 |
| hospital/2/stairs | 5 | 3.3 | 4% | food 2.0, crafting 0.7, utility 0.5, weapon 0.2 | 0 |
| hospital/2b/core_bar | 27 | 25.2 | 0% | crafting 11.8, food 6.0, utility 3.8, medical 1.4 | 0 |
| hospital/2b/core_ell | 27 | 25.2 | 0% | crafting 11.8, food 6.0, utility 3.8, medical 1.4 | 0 |
| hospital/2b/core_tee | 28 | 25.5 | 0% | crafting 11.7, food 6.0, utility 3.9, medical 1.5 | 0 |
| hospital/2b/neck | 2 | 1.4 | 31% | crafting 1.0, utility 0.4 | 0 |
| hospital/2b/seg | 3 | 2.2 | 17% | crafting 1.6, utility 0.6 | 0 |
| hospital/2b/seg_end | 2 | 1.4 | 31% | crafting 1.0, utility 0.4 | 0 |
| hospital/2b/stairs | 8 | 5.3 | 1% | food 2.9, crafting 1.3, utility 0.8, weapon 0.3 | 0 |
| hospital/3/core_bar | 29 | 25.6 | 0% | crafting 12.9, food 5.6, utility 4.4, drink 0.9 | 0 |
| hospital/3/core_ell | 28 | 23.1 | 0% | crafting 10.4, food 5.5, utility 4.1, drink 0.9 | 0 |
| hospital/3/core_tee | 25 | 21.3 | 0% | crafting 9.5, food 5.5, utility 3.7, drink 0.9 | 0 |
| hospital/3/neck | 2 | 1.4 | 31% | crafting 1.0, utility 0.4 | 0 |
| hospital/3/seg | 2 | 1.4 | 31% | crafting 1.0, utility 0.4 | 0 |
| hospital/3/seg_end | 3 | 2.2 | 17% | crafting 1.6, utility 0.6 | 0 |
| hospital/3/stairs | 8 | 5.3 | 1% | food 2.9, crafting 1.3, utility 0.8, weapon 0.3 | 0 |
| hospital/3b/core_bar | 28 | 27.0 | 0% | crafting 12.7, food 6.4, utility 3.6, medical 1.9 | 0 |
| hospital/3b/core_ell | 34 | 31.3 | 0% | crafting 15.3, food 6.5, utility 4.5, medical 2.0 | 0 |
| hospital/3b/core_tee | 30 | 28.1 | 0% | crafting 13.0, food 6.5, utility 3.8, medical 2.0 | 0 |
| hospital/3b/neck | 1 | 0.7 | 56% | crafting 0.5, utility 0.2 | 0 |
| hospital/3b/seg | 2 | 1.4 | 31% | crafting 1.0, utility 0.4 | 0 |
| hospital/3b/seg_end | 1 | 0.7 | 56% | crafting 0.5, utility 0.2 | 0 |
| hospital/3b/stairs | 9 | 5.9 | 0% | food 3.9, crafting 0.8, utility 0.8, weapon 0.3 | 0 |
| hospital/4/core_bar | 34 | 30.6 | 0% | crafting 13.1, food 8.6, utility 5.0, drink 1.3 | 0 |
| hospital/4/core_ell | 35 | 31.4 | 0% | crafting 13.3, food 8.7, utility 4.9, drink 1.3 | 0 |
| hospital/4/core_tee | 34 | 30.8 | 0% | crafting 13.2, food 8.7, utility 4.9, drink 1.2 | 0 |
| hospital/4/neck | 3 | 2.2 | 17% | crafting 1.6, utility 0.6 | 0 |
| hospital/4/seg | 1 | 0.7 | 56% | crafting 0.5, utility 0.2 | 0 |
| hospital/4/seg_end | 1 | 0.7 | 56% | crafting 0.5, utility 0.2 | 0 |
| hospital/4/stairs | 10 | 6.6 | 0% | food 3.9, crafting 1.3, utility 1.0, weapon 0.3 | 0 |
| hospital/4b/core_bar | 40 | 36.0 | 0% | crafting 16.4, food 9.3, utility 5.8, medical 1.4 | 0 |
| hospital/4b/core_ell | 43 | 39.7 | 0% | crafting 18.4, food 9.6, utility 5.8, medical 2.0 | 0 |
| hospital/4b/core_tee | 40 | 37.1 | 0% | crafting 16.5, food 9.6, utility 5.4, medical 2.0 | 0 |
| hospital/4b/neck | 4 | 2.9 | 10% | crafting 2.1, utility 0.8 | 0 |
| hospital/4b/seg | 2 | 1.4 | 31% | crafting 1.0, utility 0.4 | 0 |
| hospital/4b/seg_end | 4 | 2.9 | 10% | crafting 2.1, utility 0.8 | 0 |
| hospital/4b/stairs | 12 | 7.9 | 0% | food 4.9, crafting 1.4, utility 1.1, weapon 0.4 | 0 |
| hospital/b_archive | 4 | 4.4 | 0% | crafting 3.0, medical 0.5, utility 0.5, food 0.2 | 0 |
| hospital/b_archive_2 | 4 | 3.3 | 12% | crafting 2.5, utility 0.7, other 0.1 | 0 |
| hospital/b_boiler | 2 | 2.5 | 0% | crafting 1.4, medical 0.5, food 0.2, utility 0.1 | 0 |
| hospital/b_morgue | 2 | 1.5 | 31% | crafting 0.7, food 0.5, utility 0.2, weapon 0.0 | 0 |
| hospital/b_morgue_2 | 2 | 1.5 | 31% | crafting 0.7, food 0.5, utility 0.2, weapon 0.0 | 0 |
| hospital/b_storage | 2 | 1.2 | 35% | crafting 0.5, utility 0.2, equipment 0.2, weapon 0.1 | 0 |
| hospital/dayroom | 7 | 3.8 | 3% | food 1.9, crafting 0.7, utility 0.5, drink 0.5 | 0 |
| hospital/exam | 6 | 5.5 | 0% | crafting 2.5, food 1.6, utility 0.6, medical 0.5 | 0 |
| hospital/exam_2 | 7 | 6.2 | 0% | crafting 3.0, food 1.6, utility 0.7, medical 0.5 | 0 |
| hospital/icu | 1 | 1.9 | 0% | crafting 1.2, medical 0.5, food 0.2, drink 0.1 | 0 |
| hospital/lab | 7 | 7.4 | 0% | crafting 4.2, food 1.2, medical 1.0, utility 0.7 | 0 |
| hospital/lab_2 | 7 | 7.5 | 0% | crafting 4.3, food 1.2, medical 1.0, utility 0.7 | 0 |
| hospital/offices | 5 | 5.0 | 0% | crafting 3.5, utility 0.7, medical 0.5, food 0.2 | 0 |
| hospital/offices_2 | 6 | 5.9 | 0% | crafting 4.2, utility 0.9, medical 0.5, food 0.2 | 0 |
| hospital/offices_ruin | 6 | 7.0 | 0% | crafting 4.7, medical 1.0, utility 0.7, food 0.4 | 0 |
| hospital/pediatrics | 4 | 4.3 | 0% | crafting 2.9, utility 0.5, medical 0.5, food 0.2 | 0 |
| hospital/pharmacy | 3 | 4.4 | 0% | crafting 2.4, medical 1.0, food 0.7, drink 0.2 | 0 |
| hospital/pharmacy_2 | 3 | 4.4 | 0% | crafting 2.4, medical 1.0, food 0.7, drink 0.2 | 0 |
| hospital/private | 4 | 4.1 | 0% | crafting 2.7, utility 0.6, medical 0.5, food 0.2 | 0 |
| hospital/quarantine | 4 | 6.6 | 0% | medical 3.8, crafting 1.2, radiation 1.1, special 0.4 | 0 |
| hospital/radiology | 1 | 0.8 | 59% | crafting 0.6, utility 0.2, other 0.0 | 0 |
| hospital/staff | 13 | 12.3 | 0% | crafting 5.4, food 3.1, utility 1.8, medical 0.7 | 0 |
| hospital/staff_2 | 14 | 13.0 | 0% | crafting 5.9, food 3.1, utility 2.0, medical 0.7 | 0 |
| hospital/storage | 4 | 3.8 | 0% | crafting 2.2, medical 0.6, utility 0.4, equipment 0.2 | 0 |
| hospital/surgery | 5 | 4.7 | 0% | crafting 2.4, food 1.2, utility 0.5, medical 0.5 | 0 |
| hospital/surgery_2 | 5 | 4.7 | 0% | crafting 2.4, food 1.2, utility 0.5, medical 0.5 | 0 |
| hospital/surgery_twin | 6 | 4.0 | 2% | food 2.0, crafting 1.2, utility 0.7, weapon 0.2 | 0 |
| hospital/triage | 1 | 1.9 | 0% | crafting 1.2, medical 0.5, food 0.2, drink 0.1 | 0 |
| hospital/waiting | 2 | 1.1 | 38% | crafting 0.5, drink 0.2, utility 0.2, food 0.2 | 0 |
| hospital/ward | 2 | 1.5 | 32% | crafting 1.1, utility 0.3, equipment 0.1, other 0.0 | 0 |
| hospital/ward_2 | 5 | 5.1 | 0% | crafting 3.6, utility 0.7, medical 0.5, food 0.2 | 0 |
| hospital/ward_pair | 4 | 4.2 | 0% | crafting 2.8, medical 0.5, utility 0.5, food 0.2 | 0 |
| hospital/ward_pair_2 | 3 | 2.2 | 18% | crafting 1.6, utility 0.5, equipment 0.1, other 0.0 | 0 |
| hospital/ward_ruin | 2 | 2.6 | 0% | crafting 1.6, medical 0.5, food 0.2, utility 0.1 | 0 |
| house/brick_house | 27 | 23.2 | 0% | crafting 8.3, food 6.5, utility 5.8, weapon 1.0 | 0 |
| house/brick_house_1 | 27 | 23.0 | 0% | crafting 7.6, food 7.0, utility 5.7, weapon 1.1 | 0 |
| house/brick_house_2 | 29 | 24.2 | 0% | crafting 8.4, food 7.2, utility 5.8, weapon 1.0 | 0 |
| house/frame_house | 17 | 13.6 | 0% | food 5.5, crafting 3.6, utility 3.0, weapon 0.7 | 0 |
| house/frame_house_1 | 18 | 13.9 | 0% | food 5.7, crafting 3.7, utility 3.0, weapon 0.6 | 0 |
| house/frame_house_2 | 20 | 16.8 | 0% | food 6.2, crafting 4.7, utility 4.0, weapon 0.8 | 0 |
| house/plaster_house | 17 | 15.1 | 0% | crafting 4.9, food 4.5, utility 3.8, weapon 0.7 | 0 |
| house/plaster_house_1 | 17 | 13.7 | 0% | crafting 5.2, food 4.0, utility 3.2, weapon 0.5 | 0 |
| house/plaster_house_2 | 16 | 13.2 | 0% | crafting 4.6, food 4.0, utility 3.1, weapon 0.6 | 0 |
| house/split_house | 23 | 19.2 | 0% | food 6.2, crafting 6.2, utility 4.5, weapon 0.8 | 0 |
| house/split_house_1 | 25 | 19.3 | 0% | crafting 7.3, food 5.7, utility 4.4, weapon 0.7 | 0 |
| house/split_house_2 | 20 | 16.9 | 0% | food 6.2, crafting 4.9, utility 4.0, weapon 0.8 | 0 |
| house/wooden_house | 21 | 17.6 | 0% | food 6.2, crafting 5.2, utility 4.2, weapon 0.8 | 0 |
| house/wooden_house_1 | 20 | 16.7 | 0% | food 6.2, crafting 4.7, utility 3.9, weapon 0.8 | 0 |
| house/wooden_house_2 | 20 | 15.5 | 0% | food 5.7, crafting 4.7, utility 3.5, weapon 0.7 | 0 |
| micro/aid_2 | 1 | 0.3 | 76% | medical 0.3, other 0.0 | 0 |
| micro/camp_0 | 1 | 0.5 | 59% | food 0.2, utility 0.1, crafting 0.1, medical 0.1 | 0 |
| micro/camp_2 | 2 | 1.6 | 29% | crafting 1.0, utility 0.5, weapon 0.1, food 0.0 | 0 |
| micro/camp_3 | 1 | 0.5 | 59% | food 0.2, utility 0.1, crafting 0.1, medical 0.1 | 0 |
| micro/car_0 | 1 | 0.9 | 52% | crafting 0.5, utility 0.3, weapon 0.1, food 0.0 | 0 |
| micro/car_1 | 4 | 3.5 | 7% | crafting 1.8, utility 1.0, weapon 0.2, food 0.2 | 0 |
| micro/car_2 | 2 | 1.1 | 39% | crafting 0.5, medical 0.3, utility 0.3, weapon 0.1 | 0 |
| micro/car_3 | 3 | 1.7 | 24% | crafting 0.5, weapon 0.4, utility 0.3, equipment 0.2 | 0 |
| micro/car_4 | 3 | 2.3 | 17% | crafting 1.0, utility 0.6, weapon 0.4, equipment 0.1 | 0 |
| micro/cargo_0 | 1 | 0.2 | 78% | food 0.2, crafting 0.0, medical 0.0 | 0 |
| micro/cargo_1 | 1 | 0.6 | 62% | crafting 0.3, weapon 0.1, other 0.1, utility 0.0 | 0 |
| micro/cargo_2 | 1 | 0.6 | 62% | crafting 0.3, weapon 0.1, other 0.1, utility 0.0 | 0 |
| micro/cargo_3 | 1 | 0.9 | 52% | crafting 0.5, utility 0.3, weapon 0.1, food 0.0 | 0 |
| micro/evac_2 | 1 | 0.5 | 59% | food 0.2, utility 0.1, crafting 0.1, medical 0.1 | 0 |
| micro/evac_3 | 1 | 0.6 | 56% | equipment 0.2, weapon 0.2, other 0.1, food 0.1 | 0 |
| micro/heli_0 | 2 | 0.8 | 47% | weapon 0.3, equipment 0.2, other 0.1, food 0.1 | 0 |
| micro/heli_1 | 2 | 1.2 | 33% | food 0.3, equipment 0.2, weapon 0.2, other 0.1 | 0 |
| micro/heli_2 | 1 | 0.6 | 56% | equipment 0.2, weapon 0.2, other 0.1, food 0.1 | 0 |
| micro/plane_2 | 1 | 0.5 | 59% | food 0.2, utility 0.1, crafting 0.1, medical 0.1 | 0 |
| micro/shelter_0 | 2 | 2.6 | 1% | utility 0.9, crafting 0.7, food 0.5, weapon 0.2 | 0 |
| micro/shelter_1 | 1 | 0.2 | 84% | weapon 0.2 | 0 |
| micro/shelter_2 | 3 | 3.5 | 0% | crafting 1.4, utility 1.1, food 0.5, weapon 0.1 | 0 |
| micro/shelter_3 | 1 | 0.5 | 59% | food 0.2, utility 0.1, crafting 0.1, medical 0.1 | 0 |
| micro/truck_0 | 1 | 0.6 | 62% | crafting 0.3, weapon 0.1, other 0.1, utility 0.0 | 0 |
| micro/truck_1 | 2 | 1.4 | 32% | crafting 0.8, utility 0.3, weapon 0.2, other 0.1 | 0 |
| micro/truck_2 | 2 | 0.8 | 47% | weapon 0.3, equipment 0.2, other 0.1, food 0.1 | 0 |
| micro/truck_3 | 4 | 3.3 | 8% | crafting 2.2, utility 0.9, food 0.1, weapon 0.1 | 0 |
| micro/works_1 | 2 | 1.2 | 37% | crafting 0.6, weapon 0.2, utility 0.1, equipment 0.1 | 0 |
| micro/works_2 | 1 | 0.6 | 59% | crafting 0.3, utility 0.1, equipment 0.1, weapon 0.0 | 0 |
| military_base | 58 | 37.2 | 0% | weapon 9.5, crafting 9.5, equipment 6.1, food 3.9 | 0 |
| nuclear/boss_hall | 2 | 6.2 | 0% | radiation 2.6, other 1.4, medical 1.0, weapon 1.0 | 0 |
| nuclear/l1/archive | 10 | 7.7 | 0% | crafting 5.7, utility 1.8, other 0.2 | 0 |
| nuclear/l1/archive_b | 16 | 12.7 | 0% | crafting 9.5, utility 2.8, other 0.4 | 0 |
| nuclear/l1/briefing_hall | 4 | 3.0 | 10% | crafting 2.2, utility 0.7, other 0.0 | 0 |
| nuclear/l1/control_hall | 3 | 2.0 | 21% | crafting 1.2, utility 0.4, equipment 0.2, weapon 0.1 | 0 |
| nuclear/l1/control_room | 1 | 0.8 | 59% | crafting 0.6, utility 0.2, other 0.0 | 0 |
| nuclear/l1/control_room_b | 1 | 0.8 | 59% | crafting 0.6, utility 0.2, other 0.0 | 0 |
| nuclear/l1/corridor_0 | 2 | 1.4 | 31% | crafting 1.0, utility 0.4 | 0 |
| nuclear/l1/corridor_1 | 3 | 2.1 | 23% | crafting 1.2, utility 0.3, drink 0.2, food 0.2 | 0 |
| nuclear/l1/corridor_2 | 2 | 1.2 | 40% | crafting 0.6, drink 0.2, food 0.2, utility 0.2 | 0 |
| nuclear/l1/corridor_3 | 2 | 0.9 | 40% | food 0.4, drink 0.3, utility 0.1, crafting 0.1 | 0 |
| nuclear/l1/dormitory | 12 | 7.2 | 0% | crafting 2.3, food 2.1, utility 1.4, equipment 0.6 | 0 |
| nuclear/l1/infirmary | 15 | 9.9 | 0% | crafting 3.6, food 1.8, utility 1.5, medical 0.9 | 0 |
| nuclear/l1/infirmary_b | 18 | 11.9 | 0% | crafting 5.2, utility 2.1, food 1.3, equipment 1.0 | 0 |
| nuclear/l1/lockers | 18 | 10.8 | 0% | crafting 4.0, utility 2.0, food 1.7, equipment 1.6 | 0 |
| nuclear/l1/lockers_b | 18 | 10.8 | 0% | crafting 4.0, utility 2.0, food 1.7, equipment 1.6 | 0 |
| nuclear/l1/lounge | 7 | 3.7 | 2% | food 2.4, drink 0.5, utility 0.4, crafting 0.2 | 0 |
| nuclear/l1/lounge_b | 8 | 4.1 | 2% | food 2.5, drink 0.7, utility 0.4, crafting 0.2 | 0 |
| nuclear/l1/main_0 | 4 | 2.5 | 16% | crafting 1.2, drink 0.5, food 0.4, utility 0.3 | 0 |
| nuclear/l1/main_1 | 3 | 2.1 | 19% | crafting 1.2, utility 0.5, food 0.2, medical 0.1 | 0 |
| nuclear/l1/main_2 | 5 | 2.6 | 9% | food 0.8, crafting 0.7, drink 0.5, utility 0.4 | 0 |
| nuclear/l1/mess_hall | 14 | 10.3 | 0% | crafting 4.9, food 2.1, utility 1.6, radiation 0.6 | 0 |
| nuclear/l1/offices | 12 | 9.3 | 0% | crafting 7.0, utility 2.1, other 0.2 | 0 |
| nuclear/l1/security | 7 | 5.8 | 0% | radiation 1.3, crafting 1.1, weapon 0.9, other 0.7 | 0 |
| nuclear/l1/server | 6 | 5.7 | 0% | crafting 3.0, radiation 0.6, utility 0.6, equipment 0.6 | 0 |
| nuclear/l1/server_b | 8 | 11.1 | 0% | crafting 6.4, radiation 1.8, medical 0.7, utility 0.6 | 0 |
| nuclear/l1/storage | 2 | 1.2 | 35% | crafting 0.5, utility 0.2, equipment 0.2, weapon 0.1 | 0 |
| nuclear/l1/storage_b | 3 | 2.7 | 0% | crafting 2.1, weapon 0.2, utility 0.1, equipment 0.1 | 0 |
| nuclear/l2/control_room | 2 | 1.6 | 35% | crafting 1.2, utility 0.3, other 0.1 | 0 |
| nuclear/l2/corridor_2 | 1 | 0.2 | 84% | weapon 0.2 | 0 |
| nuclear/l2/depot | 7 | 3.8 | 0% | crafting 2.4, weapon 0.7, utility 0.2, equipment 0.2 | 0 |
| nuclear/l2/depot_b | 5 | 2.6 | 0% | crafting 1.9, weapon 0.6, other 0.1, story 0.0 | 0 |
| nuclear/l2/lab | 8 | 7.4 | 0% | crafting 4.5, utility 1.0, radiation 0.6, equipment 0.5 | 0 |
| nuclear/l2/machine_hall | 2 | 5.4 | 0% | crafting 3.3, radiation 1.2, food 0.4, medical 0.3 | 0 |
| nuclear/l2/main_1 | 2 | 0.3 | 70% | weapon 0.3 | 0 |
| nuclear/l2/main_2 | 3 | 0.5 | 59% | weapon 0.5 | 0 |
| nuclear/l2/maintenance | 7 | 7.9 | 0% | crafting 6.4, utility 0.4, equipment 0.3, weapon 0.3 | 0 |
| nuclear/l2/maintenance_b | 9 | 8.6 | 0% | crafting 6.6, utility 0.5, equipment 0.5, weapon 0.4 | 0 |
| nuclear/l2/prep_room | 9 | 5.8 | 1% | crafting 3.1, utility 1.2, equipment 0.8, weapon 0.2 | 0 |
| nuclear/l2/prep_room_b | 7 | 4.4 | 3% | crafting 2.2, utility 0.9, equipment 0.7, weapon 0.2 | 0 |
| nuclear/l2/staff_room | 16 | 9.2 | 0% | crafting 3.8, utility 1.7, equipment 1.6, drink 0.9 | 0 |
| nuclear/l2/staff_room_b | 16 | 9.3 | 0% | crafting 3.9, utility 1.8, equipment 1.6, drink 0.7 | 0 |
| nuclear/l2/tank_hall | 1 | 2.0 | 0% | crafting 1.9, other 0.1, story 0.0 | 0 |
| nuclear/l2/waste_store | 1 | 2.7 | 0% | crafting 1.7, radiation 0.6, food 0.2, medical 0.2 | 0 |
| nuclear/l2/workshop | 3 | 3.2 | 0% | crafting 2.4, utility 0.2, equipment 0.2, other 0.1 | 0 |
| nuclear/l3/approach | 1 | 0.2 | 84% | weapon 0.2 | 0 |
| nuclear/l3/cell_block | 3 | 2.2 | 21% | crafting 1.5, utility 0.4, equipment 0.1, other 0.1 | 0 |
| nuclear/l3/cell_block_b | 3 | 2.0 | 21% | crafting 1.2, utility 0.4, equipment 0.2, weapon 0.1 | 0 |
| nuclear/l3/containment | 3 | 3.7 | 0% | crafting 2.2, radiation 0.6, utility 0.2, equipment 0.2 | 0 |
| nuclear/l3/containment_b | 4 | 4.3 | 0% | crafting 2.5, radiation 0.6, utility 0.4, equipment 0.3 | 0 |
| nuclear/l3/control_cabin | 3 | 2.5 | 20% | crafting 1.9, utility 0.5, other 0.1 | 0 |
| nuclear/l3/control_cabin_b | 1 | 0.8 | 59% | crafting 0.6, utility 0.2, other 0.0 | 0 |
| nuclear/l3/high_risk_lab | 5 | 5.3 | 0% | crafting 3.5, radiation 0.6, utility 0.6, equipment 0.2 | 0 |
| nuclear/l3/high_risk_lab_b | 5 | 5.1 | 0% | crafting 3.1, radiation 0.6, utility 0.5, equipment 0.3 | 0 |
| nuclear/l3/observation | 3 | 4.1 | 0% | crafting 2.6, radiation 0.6, utility 0.3, medical 0.2 | 0 |
| nuclear/l3/quarantine_lab | 5 | 5.5 | 0% | crafting 3.5, radiation 0.6, utility 0.6, equipment 0.2 | 0 |
| nuclear/l3/reactor_annex | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2, other 0.1 | 0 |
| nuclear/l3/vault | 4 | 4.5 | 0% | radiation 1.3, weapon 0.7, other 0.7, medical 0.6 | 0 |
| nuclear/l3/vault_b | 9 | 8.7 | 0% | radiation 2.6, weapon 1.7, other 1.4, medical 1.1 | 0 |
| nuclear/silo | 10 | 14.1 | 0% | crafting 11.1, utility 1.3, story 1.0, drink 0.3 | 0 |
| nuclear/surface | 27 | 26.4 | 0% | crafting 14.7, utility 3.4, radiation 2.4, food 1.8 | 0 |
| prison | 54 | 49.7 | 0% | crafting 15.5, food 9.7, utility 8.5, weapon 6.2 | 0 |
| prison_small | 35 | 32.2 | 0% | crafting 11.1, food 5.6, utility 5.5, weapon 3.8 | 0 |
| professor_zone | 112 | 237.1 | 0% | food 92.4, crafting 66.0, utility 33.6, medical 24.4 | 0 |
| quarantine/arena | 13 | 13.8 | 0% | crafting 3.5, medical 3.3, food 2.5, weapon 1.7 | 0 |
| quarantine/camp_0 | 29 | 20.7 | 0% | crafting 7.5, utility 5.2, food 4.1, medical 1.7 | 0 |
| quarantine/camp_1 | 24 | 21.4 | 0% | crafting 9.4, utility 5.0, food 3.4, medical 1.2 | 0 |
| quarantine/gate_0 | 95 | 78.5 | 0% | crafting 42.3, utility 16.1, food 8.5, weapon 3.1 | 0 |
| quarantine/gate_1 | 93 | 72.4 | 0% | crafting 38.1, utility 15.5, food 8.4, weapon 2.7 | 0 |
| quarantine/hood_n_0 | 74 | 47.5 | 0% | food 18.6, crafting 13.6, utility 8.7, weapon 2.1 | 0 |
| quarantine/hood_n_1 | 69 | 46.6 | 0% | food 19.2, crafting 12.5, utility 8.7, weapon 2.4 | 0 |
| quarantine/hood_w_0 | 102 | 68.9 | 0% | crafting 24.9, food 21.8, utility 13.9, equipment 2.3 | 0 |
| quarantine/hood_w_1 | 93 | 62.7 | 0% | crafting 22.0, food 21.5, utility 12.1, weapon 2.2 | 0 |
| quarantine/hospital_0 | 50 | 33.1 | 0% | crafting 15.1, utility 6.2, food 5.3, medical 2.0 | 0 |
| quarantine/hospital_1 | 48 | 31.9 | 0% | crafting 14.9, utility 6.3, food 5.1, equipment 1.7 | 0 |
| quarantine/intake_0 | 39 | 29.1 | 0% | crafting 13.2, utility 7.1, food 3.2, medical 1.7 | 0 |
| quarantine/intake_1 | 40 | 33.8 | 0% | crafting 17.1, utility 7.7, food 2.9, weapon 2.1 | 0 |
| quarantine/plaza_0 | 17 | 12.5 | 0% | crafting 8.1, utility 2.2, equipment 0.7, weapon 0.4 | 0 |
| quarantine/plaza_1 | 15 | 13.5 | 0% | crafting 9.5, utility 1.5, equipment 0.7, other 0.5 | 0 |
| quarantine/staff_0 | 100 | 79.1 | 0% | crafting 44.8, utility 14.0, food 7.0, weapon 4.2 | 0 |
| quarantine/staff_1 | 102 | 78.5 | 0% | crafting 43.7, utility 13.8, food 7.5, weapon 4.4 | 0 |
| radio_tower | 22 | 19.3 | 0% | crafting 9.7, utility 3.5, food 3.5, weapon 1.0 | 0 |
| radio_tower_1 | 12 | 14.1 | 0% | crafting 7.7, utility 2.4, food 1.8, weapon 0.9 | 0 |
| research/core | 24 | 15.7 | 0% | crafting 7.7, utility 3.1, food 2.5, equipment 0.9 | 0 |
| research/l1/cafeteria | 8 | 6.6 | 0% | crafting 2.5, food 2.1, utility 0.7, drink 0.6 | 0 |
| research/l1/clinic | 5 | 3.6 | 5% | food 1.5, crafting 1.3, utility 0.6, weapon 0.1 | 0 |
| research/l1/conference | 2 | 1.5 | 33% | crafting 1.1, utility 0.4, other 0.0 | 0 |
| research/l1/corridor_plain | 1 | 0.7 | 56% | crafting 0.5, utility 0.2 | 0 |
| research/l1/decon | 4 | 2.4 | 12% | crafting 1.1, utility 0.5, equipment 0.5, weapon 0.1 | 0 |
| research/l1/dorm | 3 | 4.2 | 0% | crafting 2.6, utility 0.5, radiation 0.3, medical 0.3 | 0 |
| research/l1/dorm_2 | 4 | 4.9 | 0% | crafting 2.4, food 1.2, utility 0.5, radiation 0.3 | 0 |
| research/l1/lounge | 7 | 3.9 | 3% | crafting 1.2, food 1.2, utility 0.7, drink 0.3 | 0 |
| research/l1/office | 8 | 8.3 | 0% | crafting 5.9, utility 1.4, radiation 0.3, food 0.2 | 0 |
| research/l1/office_2 | 5 | 6.0 | 0% | crafting 4.2, utility 0.9, radiation 0.3, food 0.2 | 0 |
| research/l1/security | 4 | 4.6 | 0% | crafting 2.6, utility 0.6, equipment 0.3, medical 0.3 | 0 |
| research/l1/server | 1 | 0.8 | 59% | crafting 0.6, utility 0.2, other 0.0 | 0 |
| research/l1/storage | 8 | 8.1 | 0% | crafting 4.7, utility 0.8, weapon 0.5, radiation 0.5 | 0 |
| research/l2/chemical | 3 | 4.3 | 0% | crafting 2.5, food 0.7, utility 0.4, radiation 0.3 | 0 |
| research/l2/corridor_plain | 1 | 0.7 | 56% | crafting 0.5, utility 0.2 | 0 |
| research/l2/cryo | 2 | 1.1 | 30% | food 0.7, utility 0.2, drink 0.1, other 0.1 | 0 |
| research/l2/director | 6 | 6.7 | 0% | crafting 4.0, medical 0.9, utility 0.9, radiation 0.5 | 0 |
| research/l2/lab | 6 | 6.4 | 0% | crafting 3.7, food 1.1, utility 0.9, radiation 0.3 | 0 |
| research/l2/lab_2 | 4 | 4.9 | 0% | crafting 2.5, food 1.1, utility 0.6, radiation 0.3 | 0 |
| research/l2/office | 4 | 5.3 | 0% | crafting 3.7, utility 0.7, radiation 0.3, food 0.2 | 0 |
| research/l2/serum | 2 | 3.3 | 0% | crafting 1.0, medical 0.9, radiation 0.5, food 0.3 | 0 |
| research/l2/server | 1 | 0.8 | 59% | crafting 0.6, utility 0.2, other 0.0 | 0 |
| research/l2/surgery | 4 | 2.8 | 9% | crafting 1.2, food 1.0, utility 0.5, weapon 0.1 | 0 |
| research/l2/trial | 4 | 4.9 | 0% | crafting 2.5, food 1.1, utility 0.6, radiation 0.3 | 0 |
| research/l2/ward | 5 | 4.0 | 7% | crafting 2.9, utility 0.8, other 0.1, equipment 0.1 | 0 |
| research/l3/archive | 5 | 6.0 | 0% | crafting 3.5, medical 0.9, utility 0.7, radiation 0.5 | 0 |
| research/l3/chemical | 2 | 3.5 | 0% | crafting 1.9, food 0.7, utility 0.3, radiation 0.3 | 0 |
| research/l3/coldstore | 2 | 1.1 | 30% | food 0.7, utility 0.2, drink 0.1, other 0.1 | 0 |
| research/l3/corridor_plain | 1 | 0.7 | 56% | crafting 0.5, utility 0.2 | 0 |
| research/l3/generator | 2 | 3.4 | 0% | crafting 2.1, utility 0.3, radiation 0.3, medical 0.3 | 0 |
| research/l3/isolation | 1 | 0.8 | 59% | crafting 0.6, utility 0.2, other 0.0 | 0 |
| research/l3/observation | 3 | 2.3 | 18% | crafting 1.7, utility 0.6, other 0.0 | 0 |
| research/l3/serum_hall | 3 | 6.2 | 0% | crafting 2.6, medical 1.9, radiation 1.0, other 0.3 | 0 |
| research/l3/storage | 11 | 8.0 | 0% | crafting 4.2, weapon 1.2, utility 0.6, radiation 0.5 | 0 |
| research/surface | 13 | 18.7 | 0% | crafting 13.2, utility 1.8, story 1.0, food 1.0 | 0 |
| safe_zone_desert | 50 | 86.1 | 0% | food 29.7, crafting 23.6, medical 10.8, utility 9.9 | 0 |
| safe_zone_desert_1 | 56 | 103.1 | 0% | food 37.9, crafting 26.6, utility 13.4, medical 13.3 | 0 |
| safe_zone_desert_2 | 53 | 91.7 | 0% | food 32.9, crafting 24.0, medical 11.9, utility 11.2 | 0 |
| safe_zone_plains | 52 | 83.6 | 0% | food 27.9, crafting 24.5, medical 10.1, utility 9.5 | 0 |
| safe_zone_plains_1 | 54 | 97.1 | 0% | food 35.1, crafting 24.9, medical 12.7, utility 12.1 | 0 |
| safe_zone_plains_2 | 46 | 102.7 | 0% | food 40.3, crafting 26.1, medical 13.1, utility 11.7 | 0 |
| school | 72 | 56.2 | 0% | crafting 23.2, food 13.1, utility 10.2, equipment 3.3 | 0 |
| school_1 | 70 | 52.3 | 0% | crafting 21.5, food 11.8, utility 9.5, equipment 3.2 | 0 |
| scrapyard/bays_0 | 2 | 3.1 | 0% | crafting 1.9, utility 0.6, weapon 0.3, other 0.1 | 0 |
| scrapyard/bays_1 | 3 | 3.5 | 0% | crafting 1.9, utility 0.7, weapon 0.3, food 0.3 | 0 |
| scrapyard/car_stacks_0 | 41 | 37.0 | 0% | crafting 19.7, utility 10.7, weapon 2.5, food 1.9 | 0 |
| scrapyard/car_stacks_1 | 18 | 16.6 | 0% | crafting 8.7, utility 4.3, weapon 1.5, food 0.8 | 0 |
| scrapyard/containers_0 | 5 | 7.0 | 0% | crafting 3.9, utility 1.4, weapon 0.8, other 0.3 | 0 |
| scrapyard/containers_1 | 4 | 6.3 | 0% | crafting 3.4, utility 1.2, weapon 0.8, other 0.3 | 0 |
| scrapyard/crusher_0 | 6 | 6.6 | 0% | crafting 3.7, utility 1.6, weapon 0.6, food 0.3 | 0 |
| scrapyard/crusher_1 | 10 | 9.8 | 0% | crafting 5.6, utility 2.6, weapon 0.7, food 0.4 | 0 |
| scrapyard/hub_0 | 6 | 6.2 | 0% | crafting 3.6, utility 1.3, weapon 0.6, other 0.3 | 0 |
| scrapyard/hub_1 | 7 | 7.5 | 0% | crafting 4.1, utility 1.9, weapon 0.6, food 0.3 | 0 |
| scrapyard/office_0 | 13 | 12.4 | 0% | crafting 6.4, utility 2.7, food 1.7, weapon 0.7 | 0 |
| scrapyard/office_1 | 12 | 11.5 | 0% | crafting 5.5, utility 2.4, food 1.7, weapon 0.7 | 0 |
| scrapyard/tires_0 | 4 | 4.7 | 0% | crafting 2.8, utility 1.1, weapon 0.4, food 0.2 | 0 |
| scrapyard/tires_1 | 4 | 4.7 | 0% | crafting 2.8, utility 1.1, weapon 0.4, food 0.2 | 0 |
| sea/cargo_ship | 43 | 196.7 | 0% | crafting 94.9, food 33.7, other 31.3, utility 18.8 | 324 |
| sea/fishing_boat | 1 | 3.9 | 0% | crafting 1.3, food 0.7, other 0.7, utility 0.7 | 0 |
| sea/life_raft | 2 | 3.5 | 0% | food 1.8, medical 0.5, utility 0.4, crafting 0.3 | 0 |
| sea/oil_rig | 11 | 23.8 | 0% | crafting 11.4, food 4.8, utility 2.6, other 2.1 | 0 |
| sea/sailboat | 1 | 3.9 | 0% | crafting 1.3, food 0.7, other 0.7, utility 0.7 | 0 |
| sea/speedboat | 2 | 4.4 | 0% | crafting 1.4, food 0.9, utility 0.8, other 0.7 | 0 |
| waste_depot/casks_0 | 1 | 2.0 | 3% | crafting 1.3, radiation 0.4, food 0.1, medical 0.1 | 0 |
| waste_depot/casks_1 | 1 | 2.0 | 3% | crafting 1.3, radiation 0.4, food 0.1, medical 0.1 | 0 |
| waste_depot/dock_0 | 7 | 5.1 | 0% | crafting 2.4, weapon 0.8, other 0.6, medical 0.4 | 0 |
| waste_depot/dock_1 | 7 | 5.1 | 0% | crafting 2.4, weapon 0.8, other 0.6, medical 0.4 | 0 |
| waste_depot/gatehouse_0 | 3 | 3.5 | 1% | crafting 1.7, radiation 0.4, food 0.3, utility 0.3 | 0 |
| waste_depot/gatehouse_1 | 3 | 3.5 | 1% | crafting 1.7, radiation 0.4, food 0.3, utility 0.3 | 0 |
| waste_depot/hub_0 | 18 | 15.0 | 0% | crafting 7.1, utility 2.0, radiation 1.9, food 1.3 | 0 |
| waste_depot/hub_1 | 18 | 15.2 | 0% | crafting 7.4, utility 2.0, radiation 1.9, food 1.3 | 0 |
| waste_depot/ponds_0 | 1 | 2.0 | 3% | crafting 1.3, radiation 0.4, food 0.1, medical 0.1 | 0 |
| waste_depot/ponds_1 | 1 | 2.0 | 3% | crafting 1.3, radiation 0.4, food 0.1, medical 0.1 | 0 |
| waste_depot/trenches_0 | 2 | 2.6 | 1% | crafting 1.3, radiation 0.4, food 0.2, equipment 0.2 | 0 |
| waste_depot/trenches_1 | 2 | 2.6 | 1% | crafting 1.3, radiation 0.4, food 0.2, equipment 0.2 | 0 |
| waste_depot/warehouse_0 | 15 | 11.7 | 0% | crafting 6.0, utility 1.5, equipment 1.4, radiation 0.8 | 0 |
| waste_depot/warehouse_1 | 14 | 11.1 | 0% | crafting 5.7, utility 1.4, equipment 1.4, radiation 0.8 | 0 |

## Değerli blok kullanımı (yapıların sökülmesi)

Yalnızca vanilla tariflerle tekrar malzemeye çevrilebilen bloklar sayılır (demir eşdeğeri; altın 3, elmas 20 demir). Demir parmaklık, örs, huni, kazan, ray, zincir vanilla'da geri çevrilemez; Create gibi modlarla geri dönüşüm ayrıca doğrulanmalıdır.

| Dosya | Blok: adet | Demir eşdeğeri |
|---|---|---|
| sea/cargo_ship | iron_block: 36 | 324 |

## Eşya nadirliği (herhangi bir tabloda konteyner başına en yüksek görünme olasılığı)

| Eşya | En yüksek olasılık | Önerilen nadirlik |
|---|---|---|
| minecraft:paper | 100.0% | very_common |
| deadmeridian:classified_file | 100.0% | very_common |
| deadmeridian:bandage | 56.5% | very_common |
| deadmeridian:iodine_pills | 56.0% | very_common |
| deadmeridian:smoke_grenade | 49.2% | common |
| deadmeridian:grenade | 48.9% | common |
| deadmeridian:first_aid_kit | 45.9% | common |
| deadmeridian:sulfuric_acid | 43.6% | common |
| minecraft:iron_ingot | 43.3% | common |
| deadmeridian:antidote | 40.7% | common |
| deadmeridian:police_baton | 40.1% | common |
| deadmeridian:painkillers | 38.9% | common |
| deadmeridian:canned_tuna | 36.3% | common |
| deadmeridian:canned_beans | 35.9% | common |
| deadmeridian:hmg_belt | 35.4% | common |
| minecraft:netherite_scrap | 35.3% | common |
| deadmeridian:police_leggings | 34.8% | common |
| deadmeridian:police_boots | 34.8% | common |
| minecraft:redstone | 33.7% | common |
| deadmeridian:police_chestplate | 33.7% | common |
| deadmeridian:police_helmet | 33.1% | common |
| deadmeridian:molotov | 32.8% | common |
| minecraft:glass_bottle | 32.4% | common |
| deadmeridian:aramid_polymer | 32.0% | common |
| deadmeridian:pipe_bomb | 31.7% | common |
| minecraft:book | 30.0% | common |
| minecraft:torch | 29.9% | common |
| minecraft:coal | 29.8% | common |
| minecraft:string | 28.6% | common |
| minecraft:rotten_flesh | 27.2% | common |
| minecraft:bread | 26.5% | common |
| deadmeridian:coin | 26.4% | common |
| minecraft:apple | 26.3% | common |
| deadmeridian:banknote | 26.3% | common |
| minecraft:copper_ingot | 26.0% | common |
| deadmeridian:energy_drink | 24.4% | common |
| minecraft:fishing_rod | 23.6% | common |
| minecraft:gunpowder | 23.0% | common |
| deadmeridian:empty_gasoline_can | 22.4% | common |
| minecraft:chain | 22.3% | common |
| deadmeridian:gasoline_can | 22.1% | common |
| minecraft:iron_nugget | 20.8% | common |
| deadmeridian:ballistic_plate | 19.6% | uncommon |
| minecraft:cookie | 19.1% | uncommon |
| deadmeridian:kevlar_fabric | 19.1% | uncommon |
| deadmeridian:kevlar_fiber | 19.1% | uncommon |
| minecraft:baked_potato | 18.1% | uncommon |
| deadmeridian:aa_shell | 18.0% | uncommon |
| deadmeridian:canned_peaches | 17.9% | uncommon |
| deadmeridian:canned_corn | 17.9% | uncommon |
| deadmeridian:crowbar | 17.9% | uncommon |
| deadmeridian:canned_luncheon_meat | 17.7% | uncommon |
| deadmeridian:can_opener | 17.6% | uncommon |
| deadmeridian:canned_peas | 17.3% | uncommon |
| deadmeridian:canned_sardines | 16.9% | uncommon |
| deadmeridian:pipe_wrench | 16.9% | uncommon |
| minecraft:leather | 16.7% | uncommon |
| deadmeridian:torn_cloth | 16.4% | uncommon |
| deadmeridian:canned_tomato_soup | 16.1% | uncommon |
| deadmeridian:geiger_counter | 15.8% | uncommon |
| minecraft:bucket | 15.3% | uncommon |
| deadmeridian:canned_stew | 15.3% | uncommon |
| minecraft:potato | 15.3% | uncommon |
| minecraft:candle | 14.9% | uncommon |
| minecraft:map | 14.8% | uncommon |
| minecraft:white_wool | 14.5% | uncommon |
| minecraft:compass | 14.3% | uncommon |
| minecraft:writable_book | 14.3% | uncommon |
| minecraft:carrot | 14.0% | uncommon |
| minecraft:ink_sac | 13.9% | uncommon |
| minecraft:sugar | 13.0% | uncommon |
| minecraft:wheat_seeds | 13.0% | uncommon |
| minecraft:flint_and_steel | 12.8% | uncommon |
| minecraft:bone | 12.7% | uncommon |
| deadmeridian:military_radio | 11.6% | uncommon |
| deadmeridian:hazmat_chestplate | 11.5% | uncommon |
| deadmeridian:hazmat_boots | 11.4% | uncommon |
| minecraft:stick | 11.3% | uncommon |
| minecraft:golden_apple | 10.9% | uncommon |
| deadmeridian:hazmat_leggings | 10.6% | uncommon |
| minecraft:brick | 10.4% | uncommon |
| deadmeridian:hazmat_helmet | 10.1% | uncommon |
| deadmeridian:metal_pipe | 10.0% | uncommon |
| minecraft:iron_bars | 9.9% | uncommon |
| minecraft:rail | 9.8% | uncommon |
| deadmeridian:hunting_knife | 7.9% | uncommon |
| minecraft:clock | 7.8% | uncommon |
| minecraft:bowl | 7.4% | uncommon |
| minecraft:spyglass | 7.0% | uncommon |
| minecraft:charcoal | 6.9% | rare |
| deadmeridian:hammer | 6.8% | rare |
| deadmeridian:machete | 6.2% | rare |
| deadmeridian:baseball_bat | 5.9% | rare |
| minecraft:honey_bottle | 5.8% | rare |
| deadmeridian:forest_boots | 5.6% | rare |
| deadmeridian:forest_helmet | 5.6% | rare |
| deadmeridian:desert_boots | 5.4% | rare |
| deadmeridian:sledgehammer | 5.3% | rare |
| deadmeridian:desert_helmet | 5.3% | rare |
| deadmeridian:desert_leggings | 5.2% | rare |
| deadmeridian:bite_guard | 5.1% | rare |
| deadmeridian:desert_chestplate | 5.1% | rare |
| deadmeridian:forest_chestplate | 5.1% | rare |
| deadmeridian:forest_leggings | 5.0% | rare |
| minecraft:gold_ingot | 4.8% | rare |
| deadmeridian:motion_sensor | 4.4% | rare |
| deadmeridian:keycard | 4.0% | rare |
| minecraft:shears | 3.6% | rare |
| minecraft:spider_eye | 3.4% | rare |
| deadmeridian:cleaver | 3.2% | rare |
| minecraft:melon_slice | 3.1% | rare |
| deadmeridian:night_chestplate | 3.0% | rare |
| deadmeridian:night_boots | 2.8% | rare |
| minecraft:wheat | 2.8% | rare |
| minecraft:egg | 2.7% | rare |
| deadmeridian:night_helmet | 2.6% | rare |
| minecraft:name_tag | 2.6% | rare |
| deadmeridian:night_leggings | 2.6% | rare |
| minecraft:feather | 2.2% | rare |
| deadmeridian:firefighter_chestplate | 1.8% | very_rare |
| deadmeridian:firefighter_helmet | 1.6% | very_rare |
| deadmeridian:firefighter_boots | 1.5% | very_rare |
| deadmeridian:firefighter_leggings | 1.3% | very_rare |
