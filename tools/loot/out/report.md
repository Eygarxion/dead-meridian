# Loot analizi (simülasyon, aday düzeyi)

Her tablo 3000 kez gerçek tablo mantığıyla (pool, ağırlık, random_chance, set_count, ScarceLoot, ExtraLoot) simüle edildi. Oyun içi test değildir.

## Tablo başına (bonussuz / %30 yetenek bonusu)

| Tablo | Boş | Ort. eşya | Kategoriler (bonussuz) | Ort. eşya %30 bonus |
|---|---|---|---|---|
| chests/boss_arena | 0% | 6.8 | medical 2.1, crafting 1.7, weapon 1.3, food 1.2, drink 0.4 | 8.1 |
| chests/city | 1% | 2.2 | crafting 1.0, utility 0.6, food 0.2, weapon 0.1, medical 0.1, drink 0.0, special 0.0 | 2.7 |
| chests/city_police | 1% | 5.0 | ammo 3.5, equipment 0.8, weapon 0.5, medical 0.2 | 6.0 |
| chests/city_store | 2% | 2.2 | food 0.7, utility 0.6, crafting 0.6, drink 0.2, medical 0.1 | 2.7 |
| chests/classified | 0% | 8.5 | crafting 7.5, story 1.0 | 10.0 |
| chests/gas_station | 0% | 2.4 | crafting 0.9, weapon 0.6, food 0.4, utility 0.3, drink 0.1, special 0.0 | 3.1 |
| chests/hospital | 0% | 1.9 | crafting 1.1, medical 0.5, food 0.2, drink 0.1, special 0.0 | 2.4 |
| chests/hospital_rare | 0% | 1.5 | medical 1.1, radiation 0.4, special 0.1 | 2.0 |
| chests/house | 1% | 2.1 | utility 0.8, food 0.5, crafting 0.5, weapon 0.1, medical 0.1, drink 0.0, special 0.0 | 2.6 |
| chests/military_armory | 0% | 44.2 | ammo 38.2, weapon 3.6, equipment 2.0, medical 0.4, utility 0.1 | 51.2 |
| chests/military_base | 0% | 10.1 | ammo 8.6, equipment 0.8, weapon 0.3, food 0.2, medical 0.1, special 0.0, utility 0.0 | 11.9 |
| chests/nuclear_facility | 0% | 5.9 | ammo 3.1, crafting 1.6, radiation 0.6, food 0.2, medical 0.2, weapon 0.1, drink 0.0 | 6.9 |
| chests/nuclear_lab | 0% | 2.5 | crafting 1.7, radiation 0.6, medical 0.2 | 3.1 |
| chests/nuclear_medical | 36% | 0.7 | food 0.3, medical 0.2, radiation 0.2, drink 0.0 | 0.9 |
| chests/nuclear_quarters | 0% | 2.1 | crafting 1.8, food 0.2, drink 0.0, story 0.0 | 2.5 |
| chests/nuclear_rare | 0% | 36.7 | ammo 31.7, equipment 1.5, weapon 1.5, radiation 1.3, medical 0.5, utility 0.1, special 0.1 | 42.6 |
| chests/nuclear_storage | 0% | 5.0 | ammo 3.2, crafting 1.7, story 0.0 | 5.9 |
| chests/prison | 4% | 1.5 | food 0.4, utility 0.4, crafting 0.3, weapon 0.2, medical 0.0, special 0.0 | 1.9 |
| chests/prison_armory | 0% | 33.8 | ammo 29.1, equipment 2.3, weapon 1.7, medical 0.7 | 39.3 |
| chests/radio_tower | 0% | 1.9 | crafting 1.1, utility 0.3, food 0.2, weapon 0.1, medical 0.1, drink 0.0, special 0.0 | 2.3 |
| chests/research_facility | 0% | 2.8 | crafting 1.8, radiation 0.3, food 0.2, medical 0.2, utility 0.2, drink 0.0, story 0.0 | 3.5 |
| chests/research_rare | 0% | 2.6 | medical 1.0, crafting 0.9, radiation 0.5, utility 0.1, special 0.1, story 0.0 | 3.3 |
| chests/safe_zone_armory | 0% | 18.5 | ammo 14.0, weapon 2.3, equipment 1.5, crafting 0.5, medical 0.2, utility 0.1 | 21.6 |
| chests/safe_zone_house | 0% | 7.7 | ammo 2.8, food 2.5, utility 1.0, medical 0.8, crafting 0.6, drink 0.1 | 9.0 |
| chests/safe_zone_medical | 0% | 2.2 | medical 2.0, radiation 0.2 | 2.7 |
| chests/safe_zone_supply | 0% | 7.3 | crafting 3.9, food 3.3, special 0.0 | 8.4 |
| chests/school | 0% | 3.1 | crafting 1.2, food 1.1, utility 0.5, other 0.1, weapon 0.1, drink 0.0, medical 0.0, special 0.0 | 3.8 |
| chests/scrapyard | 1% | 2.4 | crafting 1.3, utility 0.4, weapon 0.3, food 0.1, other 0.1, medical 0.0, drink 0.0, radiation 0.0 | 3.0 |
| chests/scrapyard_office | 0% | 2.9 | crafting 1.1, ammo 0.7, utility 0.5, food 0.2, radiation 0.1, medical 0.1, weapon 0.1, drink 0.0, special 0.0 | 3.5 |
| chests/waste_depot | 2% | 2.4 | crafting 1.2, ammo 0.5, radiation 0.4, food 0.1, medical 0.1, drink 0.0, weapon 0.0 | 3.0 |
| chests/waste_depot_control | 0% | 5.0 | ammo 3.3, radiation 1.0, medical 0.4, weapon 0.1, utility 0.0, story 0.0 | 5.9 |
| containers/ambulance | 79% | 0.2 | medical 0.2 | 0.2 |
| containers/ammo_crate | 0% | 25.4 | ammo 25.3, weapon 0.2 | 25.6 |
| containers/backpack | 60% | 0.5 | food 0.2, utility 0.1, crafting 0.1, medical 0.1, drink 0.0 | 0.5 |
| containers/car | 52% | 0.9 | crafting 0.4, utility 0.3, weapon 0.1, food 0.0, other 0.0, medical 0.0, drink 0.0 | 0.9 |
| containers/dumpster | 49% | 1.0 | crafting 0.7, utility 0.3, food 0.0, weapon 0.0 | 1.0 |
| containers/filing_cabinet | 59% | 0.8 | crafting 0.6, utility 0.2, other 0.0 | 0.8 |
| containers/fridge | 54% | 0.6 | food 0.4, utility 0.1, drink 0.0, other 0.0, crafting 0.0 | 0.6 |
| containers/kitchen_counter | 54% | 0.6 | food 0.5, utility 0.1, weapon 0.1, crafting 0.0 | 0.6 |
| containers/lab_barrel | 68% | 0.4 | crafting 0.4, medical 0.1, radiation 0.0 | 0.5 |
| containers/locker | 58% | 0.6 | crafting 0.3, utility 0.1, equipment 0.1, drink 0.0, weapon 0.0, medical 0.0 | 0.6 |
| containers/luggage | 80% | 0.2 | crafting 0.1, utility 0.1, medical 0.0 | 0.2 |
| containers/mailbox | 70% | 0.4 | crafting 0.4, utility 0.0 | 0.4 |
| containers/medical_barrel | 83% | 0.2 | crafting 0.1, medical 0.1 | 0.2 |
| containers/military_vehicle | 41% | 4.5 | ammo 3.8, equipment 0.3, weapon 0.2, food 0.1, other 0.1, medical 0.0 | 4.5 |
| containers/police_car | 45% | 2.7 | ammo 1.9, crafting 0.3, weapon 0.2, utility 0.2, equipment 0.1, medical 0.0 | 2.7 |
| containers/relief | 78% | 0.2 | food 0.2, crafting 0.0, medical 0.0 | 0.2 |
| containers/storage_barrel | 56% | 0.7 | food 0.3, crafting 0.3, utility 0.1, medical 0.0, other 0.0 | 0.7 |
| containers/stove | 67% | 0.3 | food 0.2, crafting 0.1, utility 0.1 | 0.3 |
| containers/trash_bin | 56% | 0.7 | crafting 0.5, utility 0.2 | 0.7 |
| containers/trunk | 80% | 0.2 | crafting 0.2, utility 0.0 | 0.2 |
| containers/vending_machine | 68% | 0.4 | drink 0.2, food 0.2 | 0.4 |
| containers/wardrobe | 56% | 0.7 | crafting 0.5, utility 0.1, equipment 0.1 | 0.7 |
| containers/work_truck | 61% | 0.6 | crafting 0.3, weapon 0.2, other 0.1, utility 0.0 | 0.5 |

## Yapı başına (NBT konteyner sayımı × tablo beklentisi)

Çok parçalı jigsaw yapılarda (hospital, research, nuclear, scrapyard, waste_depot, city) her parça dosyası ayrı satırdır; gerçek yapı birkaç parçadan oluşur.

| Yapı/parça | Konteynerler | Ort. eşya | Tamamen boş olasılığı | Kategoriler | Değerli blok (demir eşdeğeri) |
|---|---|---|---|---|---|
| blacksite/arena | 1 | 36.7 | 0% | ammo 31.7, equipment 1.5, weapon 1.5, radiation 1.3 | 0 |
| blacksite/b1/admin_pool | 1 | 0.5 | 60% | food 0.2, utility 0.1, crafting 0.1, medical 0.1 | 0 |
| blacksite/b1/admin_pool_b | 3 | 2.0 | 19% | crafting 1.1, utility 0.5, food 0.2, medical 0.1 | 0 |
| blacksite/b1/archive_stacks | 35 | 28.9 | 0% | crafting 22.0, utility 5.8, other 0.9, food 0.2 | 0 |
| blacksite/b1/archive_stacks_b | 23 | 19.4 | 0% | crafting 14.9, utility 3.7, other 0.6, food 0.2 | 0 |
| blacksite/b1/canteen | 8 | 4.4 | 2% | food 2.1, drink 0.7, crafting 0.7, utility 0.6 | 0 |
| blacksite/b1/canteen_b | 7 | 4.3 | 2% | food 2.5, crafting 0.7, utility 0.6, weapon 0.3 | 0 |
| blacksite/b1/chem_lab | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2 | 0 |
| blacksite/b1/chem_lab_b | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2 | 0 |
| blacksite/b1/corridor_0 | 1 | 0.7 | 56% | crafting 0.5, utility 0.2 | 0 |
| blacksite/b1/corridor_3 | 1 | 0.7 | 56% | crafting 0.5, utility 0.2 | 0 |
| blacksite/b1/cryo_bank | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2 | 0 |
| blacksite/b1/cryo_bank_b | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2 | 0 |
| blacksite/b1/data_core | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2 | 0 |
| blacksite/b1/data_core_b | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2 | 0 |
| blacksite/b1/lounge | 5 | 2.6 | 9% | food 0.7, crafting 0.7, drink 0.5, utility 0.5 | 0 |
| blacksite/b1/lounge_b | 4 | 2.1 | 16% | crafting 0.6, food 0.5, drink 0.5, utility 0.3 | 0 |
| blacksite/b1/main_0 | 2 | 1.4 | 31% | crafting 1.1, utility 0.4 | 0 |
| blacksite/b1/main_1 | 2 | 1.4 | 31% | crafting 1.1, utility 0.4 | 0 |
| blacksite/b1/main_3 | 2 | 1.4 | 31% | crafting 1.1, utility 0.4 | 0 |
| blacksite/b1/manager_office | 1 | 2.1 | 0% | crafting 1.8, food 0.2, drink 0.0, story 0.0 | 0 |
| blacksite/b1/manager_office_b | 1 | 2.1 | 0% | crafting 1.8, food 0.2, drink 0.0, story 0.0 | 0 |
| blacksite/b1/open_lab | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2 | 0 |
| blacksite/b1/sample_vault | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2 | 0 |
| blacksite/b1/sample_vault_b | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2 | 0 |
| blacksite/b1/security_post | 3 | 31.0 | 0% | ammo 28.5, crafting 2.0, weapon 0.2, utility 0.1 | 0 |
| blacksite/b1/security_post_b | 3 | 6.2 | 0% | ammo 3.2, crafting 2.3, utility 0.3, equipment 0.2 | 0 |
| blacksite/b1/specimen_ring | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2 | 0 |
| blacksite/b1/specimen_ring_b | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2 | 0 |
| blacksite/b1/washroom | 3 | 1.9 | 15% | food 1.4, utility 0.2, weapon 0.2, crafting 0.1 | 0 |
| blacksite/b1/washroom_b | 3 | 1.9 | 15% | food 1.4, utility 0.2, weapon 0.2, crafting 0.1 | 0 |
| blacksite/b1/workshop | 1 | 5.0 | 0% | ammo 3.2, crafting 1.7, story 0.0 | 0 |
| blacksite/b1/workshop_b | 3 | 6.2 | 0% | ammo 3.2, crafting 2.3, utility 0.3, equipment 0.2 | 0 |
| blacksite/b2/control_deck | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2 | 0 |
| blacksite/b2/control_deck_b | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2 | 0 |
| blacksite/b2/decon | 2 | 1.2 | 34% | crafting 0.5, utility 0.3, equipment 0.2, drink 0.1 | 0 |
| blacksite/b2/decon_b | 3 | 1.8 | 20% | crafting 0.8, utility 0.4, equipment 0.3, drink 0.1 | 0 |
| blacksite/b2/director_lab | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2 | 0 |
| blacksite/b2/director_lab_b | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2 | 0 |
| blacksite/b2/monitor_nook | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2 | 0 |
| blacksite/b2/monitor_nook_b | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2 | 0 |
| blacksite/b2/pod_hall | 3 | 37.9 | 0% | ammo 31.7, equipment 1.7, weapon 1.5, radiation 1.3 | 0 |
| blacksite/b2/pod_hall_b | 3 | 37.9 | 0% | ammo 31.7, equipment 1.7, weapon 1.5, radiation 1.3 | 0 |
| blacksite/b2/ring_ward | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2 | 0 |
| blacksite/b2/ring_ward_b | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2 | 0 |
| blacksite/b2/server_core | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2 | 0 |
| blacksite/b2/server_core_b | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2 | 0 |
| blacksite/b2/specimen_vault | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2 | 0 |
| blacksite/b2/specimen_vault_b | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2 | 0 |
| blacksite/b2/test_chamber | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2 | 0 |
| blacksite/b2/test_chamber_b | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2 | 0 |
| blacksite/b2/vault | 1 | 36.7 | 0% | ammo 31.7, equipment 1.5, weapon 1.5, radiation 1.3 | 0 |
| blacksite/b2/vault_b | 1 | 36.7 | 0% | ammo 31.7, equipment 1.5, weapon 1.5, radiation 1.3 | 0 |
| blacksite/core | 1 | 0.7 | 56% | crafting 0.5, utility 0.2 | 0 |
| blacksite/surface | 28 | 36.0 | 0% | ammo 13.5, crafting 13.1, utility 3.6, food 2.9 | 0 |
| burn_pit/east_0 | 39 | 63.5 | 0% | ammo 31.7, crafting 20.7, utility 5.7, equipment 2.0 | 0 |
| burn_pit/east_1 | 37 | 66.6 | 0% | ammo 35.5, crafting 19.9, utility 5.4, equipment 2.0 | 0 |
| burn_pit/main | 146 | 172.7 | 0% | crafting 70.1, ammo 29.1, utility 27.4, food 12.9 | 0 |
| burn_pit/south_0 | 73 | 59.4 | 0% | crafting 25.3, food 9.7, utility 9.2, ammo 7.3 | 0 |
| burn_pit/south_1 | 78 | 69.6 | 0% | crafting 26.5, ammo 12.5, utility 10.5, food 9.7 | 0 |
| burn_pit/west_0 | 17 | 18.4 | 0% | crafting 9.1, utility 3.6, ammo 3.2, weapon 0.6 | 0 |
| burn_pit/west_1 | 18 | 23.4 | 0% | crafting 10.8, ammo 6.5, utility 3.6, weapon 0.6 | 0 |
| city/core/civic_tower | 131 | 96.9 | 0% | crafting 49.1, utility 20.6, food 19.0, weapon 2.7 | 0 |
| city/core/collapsed_tower | 82 | 57.8 | 0% | crafting 28.3, food 12.3, utility 11.9, weapon 1.7 | 0 |
| city/core/construction_tower | 2 | 4.4 | 0% | crafting 2.1, utility 1.3, food 0.5, weapon 0.3 | 0 |
| city/core/finance_tower | 128 | 93.2 | 0% | crafting 44.1, food 21.0, utility 19.2, weapon 2.9 | 0 |
| city/core/gutted_tower | 100 | 72.5 | 0% | crafting 37.5, utility 15.4, food 13.9, weapon 1.9 | 0 |
| city/core/insurance_tower | 113 | 77.4 | 0% | crafting 39.6, utility 15.6, food 15.5, drink 2.0 | 0 |
| city/core/media_tower | 141 | 101.4 | 0% | crafting 53.4, utility 21.0, food 18.3, drink 2.7 | 0 |
| city/mid/apartments_brick | 37 | 23.9 | 0% | crafting 8.2, food 8.1, utility 4.6, equipment 1.3 | 0 |
| city/mid/apartments_concrete | 29 | 26.0 | 0% | crafting 8.9, utility 6.9, food 6.6, weapon 1.3 | 0 |
| city/mid/brick_apartments | 118 | 79.8 | 0% | crafting 28.4, food 27.6, utility 15.4, equipment 4.1 | 0 |
| city/mid/burned_building | 24 | 18.7 | 0% | crafting 8.1, utility 4.6, food 3.7, equipment 0.9 | 0 |
| city/mid/cafe | 16 | 9.8 | 0% | food 5.3, crafting 2.0, utility 1.6, weapon 0.5 | 0 |
| city/mid/church | 2 | 2.9 | 1% | crafting 1.6, utility 0.8, food 0.2, weapon 0.1 | 0 |
| city/mid/concrete_apartments | 106 | 74.9 | 0% | food 25.9, crafting 25.3, utility 15.5, equipment 3.6 | 0 |
| city/mid/corner_store | 14 | 8.7 | 0% | crafting 3.5, food 2.2, utility 1.6, drink 0.6 | 0 |
| city/mid/park | 4 | 2.9 | 10% | crafting 2.1, utility 0.8 | 0 |
| city/mid/parking_lot | 17 | 14.8 | 0% | crafting 7.4, utility 4.5, weapon 1.1, food 0.8 | 0 |
| city/mid/plaster_apartments | 84 | 62.1 | 0% | food 21.0, crafting 20.7, utility 13.7, equipment 2.4 | 0 |
| city/mid/police_station | 46 | 140.5 | 0% | ammo 111.9, crafting 9.2, food 6.9, utility 4.6 | 0 |
| city/mid/rubble_lot | 1 | 0.9 | 52% | crafting 0.4, utility 0.3, weapon 0.1, food 0.0 | 0 |
| city/mid/shops_diner | 29 | 17.4 | 0% | food 7.6, crafting 4.7, utility 2.9, drink 1.3 | 0 |
| city/mid/shops_hardware | 27 | 16.9 | 0% | crafting 6.5, food 4.4, utility 3.4, drink 1.3 | 0 |
| city/mid/shops_market | 28 | 17.1 | 0% | crafting 7.0, food 3.6, utility 3.3, drink 1.7 | 0 |
| city/mid/shops_pharmacy | 21 | 16.7 | 0% | crafting 6.2, food 4.6, utility 3.9, drink 0.8 | 0 |
| city/mid/supermarket | 45 | 30.1 | 0% | crafting 10.4, food 8.8, utility 6.1, drink 2.1 | 0 |
| city/mid/townhouse_brick | 9 | 5.6 | 1% | food 2.4, crafting 1.7, utility 1.0, equipment 0.2 | 0 |
| city/mid/townhouse_stone | 8 | 6.2 | 0% | food 2.9, utility 1.4, crafting 1.2, weapon 0.3 | 0 |
| city/outer/empty_lot | 1 | 0.9 | 52% | crafting 0.4, utility 0.3, weapon 0.1, food 0.0 | 0 |
| city/outer/gas_station | 19 | 14.1 | 0% | food 5.8, utility 3.2, crafting 3.0, drink 0.7 | 0 |
| city/outer/modern_house | 13 | 8.1 | 0% | crafting 3.0, food 2.5, utility 1.5, equipment 0.5 | 0 |
| city/outer/modern_house_dark | 13 | 11.0 | 0% | food 3.7, crafting 3.1, utility 2.6, weapon 0.6 | 0 |
| city/outer/neighborhood_park | 2 | 1.4 | 30% | crafting 0.6, food 0.5, utility 0.3, weapon 0.1 | 0 |
| city/outer/ranch_house | 13 | 11.2 | 0% | food 3.8, crafting 3.3, utility 2.8, weapon 0.6 | 0 |
| city/outer/ranch_house_siding | 12 | 8.9 | 0% | food 3.0, crafting 2.9, utility 2.0, weapon 0.4 | 0 |
| city/plaza/statue_square | 5 | 31.0 | 0% | ammo 27.2, crafting 1.7, utility 0.9, weapon 0.6 | 0 |
| fairground/backlot_0 | 102 | 81.6 | 0% | crafting 36.6, utility 15.1, food 14.2, drink 3.8 | 0 |
| fairground/backlot_1 | 102 | 84.0 | 0% | crafting 35.7, utility 15.6, food 14.2, ammo 7.3 | 0 |
| fairground/bigtop | 26 | 23.8 | 0% | crafting 13.1, utility 5.7, food 2.7, weapon 0.7 | 0 |
| fairground/coaster_0 | 15 | 18.9 | 0% | crafting 7.4, utility 3.1, food 2.7, medical 2.6 | 0 |
| fairground/coaster_1 | 14 | 18.2 | 0% | crafting 6.9, utility 2.9, food 2.7, medical 2.6 | 0 |
| fairground/entrance_0 | 11 | 11.2 | 0% | crafting 5.4, utility 3.2, food 1.4, weapon 0.6 | 0 |
| fairground/entrance_1 | 13 | 12.4 | 0% | crafting 5.5, utility 3.4, food 2.2, weapon 0.6 | 0 |
| fairground/parking_e_0 | 22 | 25.9 | 0% | crafting 8.3, ammo 7.4, utility 4.9, weapon 2.1 | 0 |
| fairground/parking_e_1 | 22 | 23.1 | 0% | crafting 7.9, ammo 5.4, utility 4.6, weapon 1.8 | 0 |
| fairground/parking_w_0 | 21 | 18.8 | 0% | crafting 8.3, utility 4.9, ammo 1.9, weapon 1.4 | 0 |
| fairground/parking_w_1 | 27 | 23.3 | 0% | crafting 10.5, utility 6.2, ammo 1.9, weapon 1.7 | 0 |
| fairground/plaza | 14 | 7.8 | 0% | crafting 2.8, food 2.6, utility 1.6, drink 0.7 | 0 |
| fairground/rides_0 | 2 | 1.4 | 31% | crafting 1.1, utility 0.4 | 0 |
| fairground/rides_1 | 2 | 1.4 | 31% | crafting 1.1, utility 0.4 | 0 |
| fairground/west_north_0 | 22 | 24.6 | 0% | crafting 7.5, food 6.7, utility 3.9, medical 2.6 | 0 |
| fairground/west_north_1 | 22 | 28.0 | 0% | crafting 8.5, food 7.9, utility 5.0, medical 2.7 | 0 |
| hatchery/arena | 1 | 6.8 | 0% | medical 2.1, crafting 1.7, weapon 1.3, food 1.2 | 0 |
| hatchery/forest_ne_0 | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2 | 0 |
| hatchery/forest_ne_1 | 1 | 0.9 | 52% | crafting 0.4, utility 0.3, weapon 0.1, food 0.0 | 0 |
| hatchery/forest_se_0 | 3 | 6.1 | 0% | ammo 3.2, crafting 2.1, utility 0.3, food 0.2 | 0 |
| hatchery/forest_se_1 | 3 | 6.1 | 0% | ammo 3.2, crafting 2.1, utility 0.3, food 0.2 | 0 |
| hatchery/forest_sw_0 | 1 | 0.7 | 56% | crafting 0.5, utility 0.2 | 0 |
| hatchery/forest_sw_1 | 2 | 5.7 | 0% | ammo 3.2, crafting 2.2, utility 0.2, story 0.0 | 0 |
| hatchery/gate_0 | 6 | 4.6 | 3% | crafting 2.8, utility 1.2, weapon 0.2, equipment 0.1 | 0 |
| hatchery/gate_1 | 8 | 6.2 | 1% | crafting 3.8, utility 1.7, weapon 0.2, food 0.1 | 0 |
| hatchery/glass_e_0 | 2 | 10.0 | 0% | ammo 6.5, crafting 3.4, story 0.1 | 0 |
| hatchery/glass_e_1 | 5 | 24.9 | 0% | ammo 16.1, crafting 8.5, story 0.2 | 0 |
| hatchery/glass_w_0 | 5 | 24.9 | 0% | ammo 16.1, crafting 8.5, story 0.2 | 0 |
| hatchery/glass_w_1 | 5 | 24.9 | 0% | ammo 16.1, crafting 8.5, story 0.2 | 0 |
| hatchery/lab_0 | 41 | 51.2 | 0% | crafting 21.9, ammo 16.1, food 4.5, utility 4.5 | 0 |
| hatchery/lab_1 | 46 | 39.8 | 0% | crafting 19.8, food 5.9, utility 5.7, ammo 3.2 | 0 |
| nuclear/boss_hall | 2 | 73.3 | 0% | ammo 63.4, equipment 3.0, weapon 3.0, radiation 2.6 | 0 |
| nuclear/l1/archive | 10 | 7.5 | 0% | crafting 5.6, utility 1.8, other 0.1 | 0 |
| nuclear/l1/archive_b | 16 | 12.4 | 0% | crafting 9.2, utility 2.8, other 0.3 | 0 |
| nuclear/l1/briefing_hall | 4 | 2.9 | 10% | crafting 2.2, utility 0.7, other 0.0 | 0 |
| nuclear/l1/control_hall | 3 | 2.0 | 20% | crafting 1.1, utility 0.4, equipment 0.2, drink 0.1 | 0 |
| nuclear/l1/control_room | 1 | 0.8 | 59% | crafting 0.6, utility 0.2, other 0.0 | 0 |
| nuclear/l1/control_room_b | 1 | 0.8 | 59% | crafting 0.6, utility 0.2, other 0.0 | 0 |
| nuclear/l1/corridor_0 | 2 | 1.4 | 31% | crafting 1.1, utility 0.4 | 0 |
| nuclear/l1/corridor_1 | 3 | 2.0 | 24% | crafting 1.2, utility 0.3, drink 0.2, food 0.2 | 0 |
| nuclear/l1/corridor_2 | 2 | 1.2 | 40% | crafting 0.6, drink 0.2, food 0.2, utility 0.2 | 0 |
| nuclear/l1/corridor_3 | 2 | 0.9 | 41% | food 0.4, drink 0.3, utility 0.1, crafting 0.1 | 0 |
| nuclear/l1/dormitory | 12 | 7.2 | 0% | crafting 2.3, food 1.9, utility 1.5, equipment 0.5 | 0 |
| nuclear/l1/infirmary | 15 | 9.8 | 0% | crafting 3.6, food 1.7, utility 1.6, medical 0.9 | 0 |
| nuclear/l1/infirmary_b | 18 | 11.9 | 0% | crafting 5.2, utility 2.2, food 1.2, equipment 1.0 | 0 |
| nuclear/l1/lockers | 18 | 10.9 | 0% | crafting 4.0, utility 2.2, food 1.6, equipment 1.5 | 0 |
| nuclear/l1/lockers_b | 18 | 10.9 | 0% | crafting 4.0, utility 2.2, food 1.6, equipment 1.5 | 0 |
| nuclear/l1/lounge | 7 | 3.7 | 3% | food 2.3, drink 0.5, utility 0.4, crafting 0.2 | 0 |
| nuclear/l1/lounge_b | 8 | 4.1 | 2% | food 2.5, drink 0.8, utility 0.4, crafting 0.2 | 0 |
| nuclear/l1/main_0 | 4 | 2.4 | 16% | crafting 1.2, drink 0.5, food 0.3, utility 0.3 | 0 |
| nuclear/l1/main_1 | 3 | 2.0 | 20% | crafting 1.2, utility 0.5, food 0.2, medical 0.1 | 0 |
| nuclear/l1/main_2 | 5 | 2.6 | 9% | food 0.7, crafting 0.7, drink 0.5, utility 0.5 | 0 |
| nuclear/l1/mess_hall | 14 | 13.5 | 0% | crafting 4.8, ammo 3.1, food 2.0, utility 1.6 | 0 |
| nuclear/l1/offices | 12 | 9.1 | 0% | crafting 6.8, utility 2.1, other 0.2 | 0 |
| nuclear/l1/security | 7 | 89.9 | 0% | ammo 82.2, weapon 1.9, equipment 1.9, radiation 1.3 | 0 |
| nuclear/l1/server | 6 | 8.9 | 0% | ammo 3.1, crafting 3.0, utility 0.6, radiation 0.6 | 0 |
| nuclear/l1/server_b | 8 | 20.6 | 0% | ammo 9.4, crafting 6.3, radiation 1.8, medical 0.7 | 0 |
| nuclear/l1/storage | 2 | 1.2 | 34% | crafting 0.5, utility 0.3, equipment 0.2, drink 0.1 | 0 |
| nuclear/l1/storage_b | 3 | 31.0 | 0% | ammo 28.5, crafting 2.0, weapon 0.2, utility 0.1 | 0 |
| nuclear/l2/control_room | 2 | 1.6 | 35% | crafting 1.2, utility 0.3, other 0.1 | 0 |
| nuclear/l2/corridor_2 | 1 | 25.4 | 0% | ammo 25.3, weapon 0.2 | 0 |
| nuclear/l2/depot | 7 | 107.9 | 0% | ammo 104.3, crafting 2.3, weapon 0.7, utility 0.3 | 0 |
| nuclear/l2/depot_b | 5 | 106.7 | 0% | ammo 104.3, crafting 1.7, weapon 0.7, story 0.0 | 0 |
| nuclear/l2/lab | 8 | 10.6 | 0% | crafting 4.4, ammo 3.1, utility 1.0, radiation 0.6 | 0 |
| nuclear/l2/machine_hall | 2 | 11.7 | 0% | ammo 6.3, crafting 3.3, radiation 1.2, food 0.4 | 0 |
| nuclear/l2/main_1 | 2 | 50.9 | 0% | ammo 50.5, weapon 0.3 | 0 |
| nuclear/l2/main_2 | 3 | 76.3 | 0% | ammo 75.8, weapon 0.5 | 0 |
| nuclear/l2/maintenance | 7 | 42.2 | 0% | ammo 34.9, crafting 5.9, utility 0.4, equipment 0.3 | 0 |
| nuclear/l2/maintenance_b | 9 | 68.2 | 0% | ammo 60.2, crafting 6.2, utility 0.5, weapon 0.5 | 0 |
| nuclear/l2/prep_room | 9 | 5.8 | 1% | crafting 3.1, utility 1.2, equipment 0.8, drink 0.2 | 0 |
| nuclear/l2/prep_room_b | 7 | 4.4 | 2% | crafting 2.2, utility 0.9, equipment 0.7, drink 0.2 | 0 |
| nuclear/l2/staff_room | 16 | 9.3 | 0% | crafting 3.8, utility 1.8, equipment 1.5, drink 0.9 | 0 |
| nuclear/l2/staff_room_b | 16 | 9.4 | 0% | crafting 3.9, utility 2.0, equipment 1.5, drink 0.7 | 0 |
| nuclear/l2/tank_hall | 1 | 5.0 | 0% | ammo 3.2, crafting 1.7, story 0.0 | 0 |
| nuclear/l2/waste_store | 1 | 5.9 | 0% | ammo 3.1, crafting 1.6, radiation 0.6, food 0.2 | 0 |
| nuclear/l2/workshop | 3 | 6.2 | 0% | ammo 3.2, crafting 2.3, utility 0.3, equipment 0.2 | 0 |
| nuclear/l3/approach | 1 | 25.4 | 0% | ammo 25.3, weapon 0.2 | 0 |
| nuclear/l3/cell_block | 3 | 2.2 | 20% | crafting 1.5, utility 0.5, equipment 0.1, other 0.1 | 0 |
| nuclear/l3/cell_block_b | 3 | 2.0 | 20% | crafting 1.1, utility 0.4, equipment 0.2, drink 0.1 | 0 |
| nuclear/l3/containment | 3 | 3.7 | 0% | crafting 2.3, radiation 0.6, utility 0.3, equipment 0.2 | 0 |
| nuclear/l3/containment_b | 4 | 4.3 | 0% | crafting 2.5, radiation 0.6, utility 0.4, equipment 0.3 | 0 |
| nuclear/l3/control_cabin | 3 | 2.4 | 21% | crafting 1.8, utility 0.5, other 0.1 | 0 |
| nuclear/l3/control_cabin_b | 1 | 0.8 | 59% | crafting 0.6, utility 0.2, other 0.0 | 0 |
| nuclear/l3/high_risk_lab | 5 | 5.2 | 0% | crafting 3.4, utility 0.6, radiation 0.6, equipment 0.2 | 0 |
| nuclear/l3/high_risk_lab_b | 5 | 5.1 | 0% | crafting 3.1, radiation 0.6, utility 0.6, equipment 0.3 | 0 |
| nuclear/l3/observation | 3 | 7.3 | 0% | ammo 3.1, crafting 2.5, radiation 0.6, utility 0.3 | 0 |
| nuclear/l3/quarantine_lab | 5 | 8.6 | 0% | crafting 3.4, ammo 3.1, utility 0.6, radiation 0.6 | 0 |
| nuclear/l3/reactor_annex | 1 | 2.5 | 0% | crafting 1.7, radiation 0.6, medical 0.2 | 0 |
| nuclear/l3/vault | 4 | 63.3 | 0% | ammo 56.9, equipment 1.7, weapon 1.7, radiation 1.3 | 0 |
| nuclear/l3/vault_b | 9 | 176.9 | 0% | ammo 164.4, weapon 3.7, equipment 3.3, radiation 2.6 | 0 |
| nuclear/silo | 10 | 39.3 | 0% | ammo 25.3, crafting 11.0, utility 1.2, story 1.0 | 0 |
| nuclear/surface | 27 | 71.9 | 0% | ammo 45.5, crafting 14.4, utility 3.4, radiation 2.4 | 0 |
| professor_zone | 112 | 469.4 | 0% | ammo 226.3, food 92.9, crafting 67.1, utility 35.2 | 0 |
| quarantine/arena | 13 | 42.8 | 0% | ammo 29.1, crafting 3.5, medical 3.3, food 2.5 | 0 |
| quarantine/camp_0 | 29 | 24.4 | 0% | crafting 7.2, utility 5.5, food 3.7, ammo 3.5 | 0 |
| quarantine/camp_1 | 24 | 25.1 | 0% | crafting 9.2, utility 5.2, ammo 3.5, food 3.2 | 0 |
| quarantine/gate_0 | 95 | 93.4 | 0% | crafting 41.6, utility 16.5, ammo 14.7, food 8.2 | 0 |
| quarantine/gate_1 | 93 | 85.4 | 0% | crafting 37.5, utility 15.9, ammo 12.8, food 8.1 | 0 |
| quarantine/hood_n_0 | 74 | 55.1 | 0% | food 17.8, crafting 13.3, utility 9.1, ammo 7.4 | 0 |
| quarantine/hood_n_1 | 69 | 54.0 | 0% | food 18.4, crafting 12.2, utility 9.2, ammo 7.4 | 0 |
| quarantine/hood_w_0 | 102 | 70.7 | 0% | crafting 24.8, food 21.1, utility 14.2, weapon 2.7 | 0 |
| quarantine/hood_w_1 | 93 | 64.3 | 0% | crafting 21.8, food 20.7, utility 12.5, weapon 2.6 | 0 |
| quarantine/hospital_0 | 50 | 32.8 | 0% | crafting 15.1, utility 6.4, food 5.1, medical 2.0 | 0 |
| quarantine/hospital_1 | 48 | 35.7 | 0% | crafting 14.8, utility 6.4, food 5.0, ammo 3.8 | 0 |
| quarantine/intake_0 | 39 | 38.6 | 0% | crafting 12.7, ammo 9.3, utility 7.5, food 3.0 | 0 |
| quarantine/intake_1 | 40 | 49.4 | 0% | crafting 16.2, ammo 15.8, utility 8.0, food 2.8 | 0 |
| quarantine/plaza_0 | 17 | 19.3 | 0% | crafting 8.0, ammo 7.0, utility 2.2, equipment 0.7 | 0 |
| quarantine/plaza_1 | 15 | 30.3 | 0% | ammo 17.3, crafting 9.1, utility 1.5, equipment 0.8 | 0 |
| quarantine/staff_0 | 100 | 198.2 | 0% | ammo 119.7, crafting 43.6, utility 14.3, food 6.9 | 0 |
| quarantine/staff_1 | 102 | 216.7 | 0% | ammo 138.5, crafting 42.8, utility 14.2, food 7.4 | 0 |
| gas_station | 13 | 13.7 | 0% | crafting 4.8, food 3.3, utility 2.4, weapon 2.1 | 0 |
| hospital/f2/entrance | 1 | 1.9 | 0% | crafting 1.1, medical 0.5, food 0.2, drink 0.1 | 0 |
| hospital/f2/quarantine | 1 | 1.5 | 0% | medical 1.1, radiation 0.4, special 0.1 | 0 |
| hospital/f2/rooms_01 | 4 | 7.4 | 0% | crafting 4.5, medical 1.8, food 0.7, drink 0.3 | 0 |
| hospital/f2/rooms_02 | 2 | 3.7 | 0% | crafting 2.2, medical 0.9, food 0.4, drink 0.1 | 0 |
| hospital/f2/rooms_03 | 3 | 5.6 | 0% | crafting 3.4, medical 1.4, food 0.5, drink 0.2 | 0 |
| hospital/f2/rooms_04 | 2 | 3.7 | 0% | crafting 2.2, medical 0.9, food 0.4, drink 0.1 | 0 |
| hospital/f2/rooms_06 | 2 | 3.7 | 0% | crafting 2.2, medical 0.9, food 0.4, drink 0.1 | 0 |
| hospital/f2/rooms_07 | 3 | 5.6 | 0% | crafting 3.4, medical 1.4, food 0.5, drink 0.2 | 0 |
| hospital/f2/rooms_08 | 2 | 3.7 | 0% | crafting 2.2, medical 0.9, food 0.4, drink 0.1 | 0 |
| hospital/f2/rooms_09 | 3 | 5.6 | 0% | crafting 3.4, medical 1.4, food 0.5, drink 0.2 | 0 |
| hospital/f2/rooms_10 | 3 | 5.6 | 0% | crafting 3.4, medical 1.4, food 0.5, drink 0.2 | 0 |
| hospital/f2/rooms_11 | 1 | 1.9 | 0% | crafting 1.1, medical 0.5, food 0.2, drink 0.1 | 0 |
| hospital/f2/rooms_12 | 2 | 3.7 | 0% | crafting 2.2, medical 0.9, food 0.4, drink 0.1 | 0 |
| hospital/f2/rooms_13 | 2 | 3.7 | 0% | crafting 2.2, medical 0.9, food 0.4, drink 0.1 | 0 |
| hospital/f2/rooms_14 | 2 | 3.7 | 0% | crafting 2.2, medical 0.9, food 0.4, drink 0.1 | 9 |
| hospital/f2/rooms_15 | 3 | 5.6 | 0% | crafting 3.4, medical 1.4, food 0.5, drink 0.2 | 0 |
| hospital/f2/rooms_16 | 3 | 5.6 | 0% | crafting 3.4, medical 1.4, food 0.5, drink 0.2 | 0 |
| hospital/f3/entrance | 1 | 1.9 | 0% | crafting 1.1, medical 0.5, food 0.2, drink 0.1 | 0 |
| hospital/f3/quarantine | 4 | 7.1 | 0% | crafting 3.4, medical 2.5, food 0.5, radiation 0.4 | 0 |
| hospital/f3/rooms_01 | 2 | 3.7 | 0% | crafting 2.2, medical 0.9, food 0.4, drink 0.1 | 0 |
| hospital/f3/rooms_02 | 5 | 9.3 | 0% | crafting 5.6, medical 2.3, food 0.9, drink 0.4 | 0 |
| hospital/f3/rooms_03 | 2 | 3.7 | 0% | crafting 2.2, medical 0.9, food 0.4, drink 0.1 | 9 |
| hospital/f3/rooms_04 | 1 | 1.9 | 0% | crafting 1.1, medical 0.5, food 0.2, drink 0.1 | 9 |
| hospital/f3/rooms_05 | 3 | 5.6 | 0% | crafting 3.4, medical 1.4, food 0.5, drink 0.2 | 0 |
| hospital/f3/rooms_06 | 3 | 5.6 | 0% | crafting 3.4, medical 1.4, food 0.5, drink 0.2 | 0 |
| hospital/f3/rooms_07 | 2 | 3.7 | 0% | crafting 2.2, medical 0.9, food 0.4, drink 0.1 | 0 |
| hospital/f3/rooms_08 | 1 | 1.9 | 0% | crafting 1.1, medical 0.5, food 0.2, drink 0.1 | 9 |
| hospital/f3/rooms_09 | 3 | 5.6 | 0% | crafting 3.4, medical 1.4, food 0.5, drink 0.2 | 0 |
| hospital/f3/rooms_10 | 4 | 7.4 | 0% | crafting 4.5, medical 1.8, food 0.7, drink 0.3 | 0 |
| hospital/f3/rooms_11 | 2 | 3.7 | 0% | crafting 2.2, medical 0.9, food 0.4, drink 0.1 | 0 |
| hospital/f3/rooms_12 | 3 | 5.6 | 0% | crafting 3.4, medical 1.4, food 0.5, drink 0.2 | 0 |
| hospital/f3/rooms_13 | 3 | 5.6 | 0% | crafting 3.4, medical 1.4, food 0.5, drink 0.2 | 0 |
| hospital/f3/rooms_14 | 3 | 5.6 | 0% | crafting 3.4, medical 1.4, food 0.5, drink 0.2 | 9 |
| hospital/f3/rooms_15 | 2 | 3.7 | 0% | crafting 2.2, medical 0.9, food 0.4, drink 0.1 | 0 |
| hospital/f3/rooms_16 | 2 | 3.7 | 0% | crafting 2.2, medical 0.9, food 0.4, drink 0.1 | 9 |
| house/brick_house | 15 | 15.1 | 0% | food 4.7, utility 4.4, crafting 4.0, weapon 0.8 | 0 |
| house/plaster_house | 13 | 13.8 | 0% | food 4.7, utility 4.1, crafting 3.0, weapon 0.8 | 0 |
| house/wooden_house | 15 | 15.1 | 0% | food 4.7, utility 4.4, crafting 4.0, weapon 0.8 | 0 |
| military_base | 36 | 613.5 | 0% | ammo 581.4, weapon 13.2, equipment 11.2, food 2.1 | 0 |
| prison | 11 | 113.3 | 0% | ammo 87.2, weapon 7.2, equipment 6.9, food 3.5 | 0 |
| radio_tower | 8 | 9.2 | 0% | crafting 4.9, utility 1.8, food 0.8, weapon 0.7 | 0 |
| research/l1/big_cafeteria | 1 | 2.8 | 0% | crafting 1.8, radiation 0.3, food 0.2, medical 0.2 | 0 |
| research/l1/room_decon | 8 | 4.8 | 1% | crafting 2.2, utility 1.0, equipment 0.9, drink 0.3 | 0 |
| research/l1/room_dorm | 4 | 4.5 | 0% | crafting 2.5, utility 0.6, food 0.4, medical 0.4 | 0 |
| research/l1/room_office | 5 | 5.2 | 0% | crafting 2.9, utility 0.7, equipment 0.4, medical 0.4 | 0 |
| research/l1/room_security | 2 | 3.4 | 0% | crafting 2.1, utility 0.3, medical 0.3, radiation 0.3 | 0 |
| research/l1/room_storage | 5 | 81.9 | 0% | ammo 75.8, crafting 3.6, radiation 0.5, weapon 0.5 | 0 |
| research/l2/big_specimen | 2 | 5.1 | 0% | medical 2.0, crafting 1.7, radiation 0.9, utility 0.3 | 0 |
| research/l2/room_autopsy | 1 | 2.8 | 0% | crafting 1.8, radiation 0.3, food 0.2, medical 0.2 | 0 |
| research/l2/room_chemical | 1 | 2.8 | 0% | crafting 1.8, radiation 0.3, food 0.2, medical 0.2 | 0 |
| research/l2/room_director | 1 | 2.6 | 0% | medical 1.0, crafting 0.9, radiation 0.5, utility 0.1 | 0 |
| research/l2/room_lab | 1 | 2.8 | 0% | crafting 1.8, radiation 0.3, food 0.2, medical 0.2 | 0 |
| research/l2/room_office | 3 | 4.0 | 0% | crafting 2.4, utility 0.5, medical 0.3, radiation 0.3 | 0 |
| research/l3/room_archive | 4 | 4.4 | 0% | crafting 1.7, medical 1.1, utility 0.5, radiation 0.5 | 0 |
| research/l3/room_chemical | 1 | 2.8 | 0% | crafting 1.8, radiation 0.3, food 0.2, medical 0.2 | 0 |
| research/l3/room_generator | 1 | 2.8 | 0% | crafting 1.8, radiation 0.3, food 0.2, medical 0.2 | 0 |
| research/l3/room_storage | 9 | 183.6 | 0% | ammo 176.8, crafting 3.6, weapon 1.2, radiation 0.5 | 0 |
| research/l3/specimen_hall | 2 | 5.1 | 0% | medical 2.0, crafting 1.7, radiation 0.9, utility 0.3 | 0 |
| research/surface | 8 | 15.2 | 0% | crafting 11.5, utility 1.1, story 1.0, medical 0.5 | 0 |
| safe_zone_desert | 33 | 225.4 | 0% | ammo 131.4, food 35.7, crafting 23.4, medical 12.2 | 0 |
| safe_zone_plains | 33 | 225.4 | 0% | ammo 131.4, food 35.7, crafting 23.4, medical 12.2 | 0 |
| school | 60 | 99.8 | 0% | ammo 52.4, crafting 18.4, utility 9.8, food 7.6 | 0 |
| scrapyard/bays_0 | 2 | 3.1 | 0% | crafting 1.9, utility 0.6, weapon 0.3, food 0.1 | 0 |
| scrapyard/bays_1 | 9 | 6.0 | 0% | crafting 2.9, food 1.3, utility 1.3, weapon 0.3 | 0 |
| scrapyard/car_stacks_0 | 61 | 54.5 | 0% | crafting 27.4, utility 16.3, weapon 4.3, food 3.1 | 0 |
| scrapyard/car_stacks_1 | 58 | 51.9 | 0% | crafting 26.1, utility 15.5, weapon 4.1, food 2.9 | 0 |
| scrapyard/containers_0 | 3 | 5.7 | 0% | crafting 3.1, utility 1.1, weapon 0.8, food 0.3 | 0 |
| scrapyard/containers_1 | 4 | 6.4 | 0% | crafting 3.7, utility 1.3, weapon 0.8, food 0.3 | 0 |
| scrapyard/crusher_0 | 2 | 3.3 | 0% | crafting 1.8, utility 0.7, weapon 0.4, food 0.2 | 0 |
| scrapyard/crusher_1 | 2 | 3.3 | 0% | crafting 1.8, utility 0.7, weapon 0.4, food 0.2 | 0 |
| scrapyard/hub_0 | 3 | 3.9 | 0% | crafting 2.1, utility 0.7, weapon 0.6, other 0.2 | 0 |
| scrapyard/hub_1 | 5 | 5.6 | 0% | crafting 3.3, utility 1.3, weapon 0.5, food 0.2 | 0 |
| scrapyard/office_0 | 7 | 8.8 | 0% | crafting 4.7, utility 1.6, ammo 0.7, weapon 0.6 | 0 |
| scrapyard/office_1 | 8 | 9.5 | 0% | crafting 5.2, utility 1.8, ammo 0.7, weapon 0.6 | 0 |
| scrapyard/tires_0 | 3 | 4.0 | 0% | crafting 2.3, utility 0.9, weapon 0.4, food 0.2 | 0 |
| scrapyard/tires_1 | 4 | 4.7 | 0% | crafting 2.8, utility 1.1, weapon 0.4, food 0.2 | 0 |
| waste_depot/casks_0 | 1 | 2.4 | 2% | crafting 1.2, ammo 0.5, radiation 0.4, food 0.1 | 0 |
| waste_depot/casks_1 | 1 | 2.4 | 2% | crafting 1.2, ammo 0.5, radiation 0.4, food 0.1 | 0 |
| waste_depot/dock_0 | 7 | 9.5 | 0% | ammo 4.3, crafting 2.4, weapon 0.9, other 0.5 | 0 |
| waste_depot/dock_1 | 7 | 9.5 | 0% | ammo 4.3, crafting 2.4, weapon 0.9, other 0.5 | 0 |
| waste_depot/gatehouse_0 | 3 | 7.8 | 0% | ammo 4.3, crafting 1.7, radiation 0.4, weapon 0.3 | 0 |
| waste_depot/gatehouse_1 | 3 | 7.8 | 0% | ammo 4.3, crafting 1.7, radiation 0.4, weapon 0.3 | 0 |
| waste_depot/hub_0 | 6 | 11.9 | 0% | ammo 4.3, crafting 3.6, radiation 1.9, medical 0.7 | 0 |
| waste_depot/hub_1 | 6 | 11.9 | 0% | ammo 4.3, crafting 3.6, radiation 1.9, medical 0.7 | 0 |
| waste_depot/ponds_0 | 1 | 2.4 | 2% | crafting 1.2, ammo 0.5, radiation 0.4, food 0.1 | 0 |
| waste_depot/ponds_1 | 1 | 2.4 | 2% | crafting 1.2, ammo 0.5, radiation 0.4, food 0.1 | 0 |
| waste_depot/trenches_0 | 2 | 7.0 | 1% | ammo 4.3, crafting 1.2, radiation 0.4, equipment 0.3 | 0 |
| waste_depot/trenches_1 | 2 | 7.0 | 1% | ammo 4.3, crafting 1.2, radiation 0.4, equipment 0.3 | 0 |
| waste_depot/warehouse_0 | 3 | 5.5 | 0% | crafting 2.8, ammo 0.9, radiation 0.8, food 0.3 | 0 |
| waste_depot/warehouse_1 | 2 | 4.9 | 0% | crafting 2.5, ammo 0.9, radiation 0.8, food 0.3 | 0 |

## Değerli blok kullanımı (yapıların sökülmesi)

Yalnızca vanilla tariflerle tekrar malzemeye çevrilebilen bloklar sayılır (demir eşdeğeri; altın 3, elmas 20 demir). Demir parmaklık, örs, huni, kazan, ray, zincir vanilla'da geri çevrilemez; Create gibi modlarla geri dönüşüm ayrıca doğrulanmalıdır.

| Dosya | Blok: adet | Demir eşdeğeri |
|---|---|---|
| hospital/f2/rooms_14 | iron_block: 1 | 9 |
| hospital/f3/rooms_03 | iron_block: 1 | 9 |
| hospital/f3/rooms_04 | iron_block: 1 | 9 |
| hospital/f3/rooms_08 | iron_block: 1 | 9 |
| hospital/f3/rooms_14 | iron_block: 1 | 9 |
| hospital/f3/rooms_16 | iron_block: 1 | 9 |

## Eşya nadirliği (herhangi bir tabloda konteyner başına en yüksek görünme olasılığı)

| Eşya | En yüksek olasılık | Önerilen nadirlik |
|---|---|---|
| minecraft:paper | 100.0% | very_common |
| deadmeridian:classified_file | 100.0% | very_common |
| tacz:ammo#tacz:9mm | 70.9% | very_common |
| tacz:ammo#tacz:12g | 62.0% | very_common |
| deadmeridian:iodine_pills | 56.5% | very_common |
| deadmeridian:bandage | 55.5% | very_common |
| tacz:ammo#tacz:45acp | 53.1% | very_common |
| deadmeridian:smoke_grenade | 49.7% | common |
| deadmeridian:grenade | 48.9% | common |
| deadmeridian:first_aid_kit | 45.8% | common |
| tacz:ammo#tacz:556x45 | 44.2% | common |
| minecraft:iron_ingot | 43.6% | common |
| tacz:ammo#tacz:762x39 | 43.5% | common |
| deadmeridian:antidote | 43.2% | common |
| deadmeridian:police_baton | 40.9% | common |
| deadmeridian:painkillers | 40.7% | common |
| deadmeridian:sulfuric_acid | 38.3% | common |
| deadmeridian:hmg_belt | 36.2% | common |
| deadmeridian:canned_beans | 35.9% | common |
| deadmeridian:canned_tuna | 35.5% | common |
| deadmeridian:police_helmet | 35.3% | common |
| deadmeridian:police_leggings | 34.8% | common |
| minecraft:redstone | 34.0% | common |
| minecraft:book | 33.9% | common |
| deadmeridian:police_boots | 33.6% | common |
| deadmeridian:police_chestplate | 33.6% | common |
| minecraft:glass_bottle | 32.7% | common |
| minecraft:coal | 31.2% | common |
| deadmeridian:molotov | 31.0% | common |
| minecraft:torch | 31.0% | common |
| deadmeridian:pipe_bomb | 29.5% | common |
| minecraft:rotten_flesh | 27.5% | common |
| deadmeridian:aramid_polymer | 27.0% | common |
| minecraft:apple | 26.1% | common |
| deadmeridian:energy_drink | 25.6% | common |
| minecraft:bread | 25.1% | common |
| minecraft:copper_ingot | 25.0% | common |
| minecraft:string | 24.6% | common |
| minecraft:gunpowder | 23.2% | common |
| tacz:modern_kinetic_gun#tacz:glock_17 | 21.2% | common |
| deadmeridian:kevlar_fabric | 19.9% | uncommon |
| minecraft:cookie | 19.5% | uncommon |
| deadmeridian:kevlar_fiber | 19.3% | uncommon |
| tacz:modern_kinetic_gun#tacz:hk_mp5a5 | 18.8% | uncommon |
| minecraft:iron_nugget | 18.6% | uncommon |
| minecraft:baked_potato | 18.4% | uncommon |
| tacz:modern_kinetic_gun#tacz:uzi | 17.9% | uncommon |
| tacz:modern_kinetic_gun#tacz:sks_tactical | 17.7% | uncommon |
| deadmeridian:ballistic_plate | 17.6% | uncommon |
| tacz:modern_kinetic_gun#tacz:db_short | 17.6% | uncommon |
| deadmeridian:crowbar | 17.5% | uncommon |
| deadmeridian:can_opener | 17.1% | uncommon |
| deadmeridian:aa_shell | 17.1% | uncommon |
| tacz:modern_kinetic_gun#tacz:m9a4 | 16.5% | uncommon |
| deadmeridian:pipe_wrench | 16.4% | uncommon |
| minecraft:candle | 15.5% | uncommon |
| deadmeridian:canned_corn | 15.3% | uncommon |
| minecraft:leather | 15.2% | uncommon |
| deadmeridian:canned_sardines | 14.5% | uncommon |
| tacz:modern_kinetic_gun#tacz:ump45 | 14.1% | uncommon |
| tacz:modern_kinetic_gun#tacz:ak47 | 14.1% | uncommon |
| deadmeridian:canned_tomato_soup | 14.1% | uncommon |
| minecraft:map | 14.0% | uncommon |
| minecraft:potato | 13.9% | uncommon |
| deadmeridian:canned_peaches | 13.9% | uncommon |
| tacz:modern_kinetic_gun#tacz:m16a1 | 13.9% | uncommon |
| deadmeridian:canned_luncheon_meat | 13.8% | uncommon |
| minecraft:sugar | 13.8% | uncommon |
| minecraft:bone | 13.8% | uncommon |
| tacz:attachment#tacz:sight_t1 | 13.7% | uncommon |
| deadmeridian:geiger_counter | 13.7% | uncommon |
| minecraft:carrot | 13.5% | uncommon |
| deadmeridian:night_vision_goggles | 13.1% | uncommon |
| deadmeridian:canned_stew | 13.1% | uncommon |
| minecraft:writable_book | 13.0% | uncommon |
| deadmeridian:canned_peas | 12.9% | uncommon |
| minecraft:wheat_seeds | 12.5% | uncommon |
| minecraft:flint_and_steel | 12.5% | uncommon |
| minecraft:ink_sac | 12.5% | uncommon |
| tacz:modern_kinetic_gun#tacz:m870 | 12.5% | uncommon |
| deadmeridian:hazmat_boots | 11.9% | uncommon |
| deadmeridian:hazmat_helmet | 11.5% | uncommon |
| deadmeridian:hazmat_leggings | 11.5% | uncommon |
| tacz:attachment#tacz:laser_compact | 11.1% | uncommon |
| minecraft:compass | 10.8% | uncommon |
| minecraft:stick | 10.8% | uncommon |
| tacz:attachment#tacz:sight_fastfire_rifle | 10.7% | uncommon |
| deadmeridian:hazmat_chestplate | 10.7% | uncommon |
| tacz:attachment#tacz:light_extended_mag_1 | 10.7% | uncommon |
| deadmeridian:metal_pipe | 10.6% | uncommon |
| tacz:attachment#tacz:grip_vertical_ranger | 10.6% | uncommon |
| tacz:attachment#tacz:sight_okp7 | 10.4% | uncommon |
| tacz:attachment#tacz:extended_mag_1 | 10.2% | uncommon |
| tacz:attachment#tacz:sight_rmr_dot | 10.1% | uncommon |
| tacz:attachment#tacz:sight_fastfire_pistol | 9.7% | uncommon |
| tacz:attachment#tacz:sight_sro_dot | 9.7% | uncommon |
| tacz:attachment#tacz:grip_vertical_military | 9.6% | uncommon |
| minecraft:golden_apple | 9.4% | uncommon |
| minecraft:white_wool | 9.3% | uncommon |
| deadmeridian:gasoline_can | 9.2% | uncommon |
| tacz:modern_kinetic_gun#tacz:db_long | 9.1% | uncommon |
| tacz:modern_kinetic_gun#tacz:m4a1 | 9.1% | uncommon |
| tacz:attachment#tacz:oem_stock_light | 7.9% | uncommon |
| tacz:attachment#tacz:scope_retro_2x | 7.9% | uncommon |
| minecraft:honey_bottle | 7.2% | uncommon |
| deadmeridian:hammer | 7.1% | uncommon |
| tacz:attachment#tacz:laser_lopro | 7.1% | uncommon |
| tacz:attachment#tacz:stock_tactical_ar | 7.1% | uncommon |
| tacz:attachment#tacz:stock_moe | 7.0% | uncommon |
| tacz:attachment#tacz:shotgun_extended_mag_1 | 7.0% | rare |
| minecraft:bowl | 6.9% | rare |
| deadmeridian:machete | 6.9% | rare |
| tacz:attachment#tacz:sight_exp3 | 6.9% | rare |
| deadmeridian:baseball_bat | 6.8% | rare |
| minecraft:spyglass | 6.6% | rare |
| tacz:attachment#tacz:grip_td | 6.6% | rare |
| tacz:attachment#tacz:muzzle_brake_pioneer | 6.5% | rare |
| deadmeridian:hunting_knife | 6.5% | rare |
| minecraft:chain | 6.2% | rare |
| minecraft:charcoal | 6.2% | rare |
| tacz:attachment#tacz:muzzle_compensator_trident | 6.1% | rare |
| deadmeridian:desert_chestplate | 5.9% | rare |
| minecraft:clock | 5.9% | rare |
| minecraft:bucket | 5.4% | rare |
| deadmeridian:desert_leggings | 5.4% | rare |
| deadmeridian:forest_leggings | 5.3% | rare |
| deadmeridian:forest_boots | 4.9% | rare |
| deadmeridian:forest_helmet | 4.9% | rare |
| deadmeridian:forest_chestplate | 4.8% | rare |
| deadmeridian:desert_helmet | 4.8% | rare |
| tacz:modern_kinetic_gun#tacz:m1911 | 4.8% | rare |
| deadmeridian:desert_boots | 4.6% | rare |
| minecraft:shears | 4.3% | rare |
| tacz:attachment#tacz:scope_elcan_4x | 4.1% | rare |
| deadmeridian:keycard | 4.0% | rare |
| tacz:attachment#tacz:muzzle_silencer_ptilopsis | 3.8% | rare |
| deadmeridian:cleaver | 3.7% | rare |
| minecraft:spider_eye | 3.6% | rare |
| minecraft:iron_bars | 3.6% | rare |
| minecraft:rail | 3.4% | rare |
| tacz:modern_kinetic_gun#tacz:p320 | 3.3% | rare |
| minecraft:egg | 3.2% | rare |
| deadmeridian:sledgehammer | 3.1% | rare |
| minecraft:melon_slice | 2.8% | rare |
| deadmeridian:night_helmet | 2.6% | rare |
| minecraft:name_tag | 2.6% | rare |
| minecraft:wheat | 2.5% | rare |
| deadmeridian:night_boots | 2.4% | rare |
| deadmeridian:night_chestplate | 2.2% | rare |
| minecraft:feather | 2.1% | rare |
| deadmeridian:night_leggings | 2.0% | rare |
| deadmeridian:firefighter_helmet | 1.7% | very_rare |
| tacz:modern_kinetic_gun#tacz:cz75 | 1.6% | very_rare |
| deadmeridian:firefighter_chestplate | 1.6% | very_rare |
| deadmeridian:firefighter_boots | 1.4% | very_rare |
| deadmeridian:firefighter_leggings | 1.4% | very_rare |
