def grid(xs, ys, zs):
    return [(0, 0, 0)] + [(x, y, z) for y in ys for z in zs for x in xs if (x, y, z) != (0, 0, 0)]


def column(height, *extra):
    return [(0, y, 0) for y in range(height)] + list(extra)


SIGNS = ['sign_pharmacy', 'sign_market', 'sign_diner', 'sign_hardware', 'sign_cafe', 'sign_police', 'sign_hotel', 'sign_bank', 'sign_laundry',
         'sign_liquor']
BANNERS = ['banner_biohazard', 'banner_quarantine']
POSTERS = ['poster_helcar', 'poster_evacuate', 'poster_cola', 'poster_insurance']
PANELS = ['road_sign_downtown'] + SIGNS + BANNERS + POSTERS

CITY = {
    'street_lamp': column(5, (0, 4, -1)),
    'traffic_light': column(4, (0, 3, -1), (0, 3, -2), (0, 2, -2)),
    'stop_sign': column(2),
    'statue': column(4, (1, 3, 0)),
    'bus_stop': grid((-1, 0, 1), range(3), (0, 1)),
    'dumpster': grid((0, 1), [0], [0]),
    'road_sign_downtown': grid((-1, 0, 1), (0, 1), [0]),
}
CITY.update({name: grid((-1, 0, 1), [0], [0]) for name in SIGNS})
CITY.update({name: grid((-1, 0, 1), range(5), [0]) for name in BANNERS})
CITY.update({name: grid(range(-2, 3), range(3), [0]) for name in POSTERS})

FUEL = {'sign_fuel': grid((-1, 0, 1), [0], [0]), 'price_board': grid(range(-2, 3), range(3), [0])}

FAIR_SIGNS = ['sign_tickets', 'sign_snacks', 'sign_prizes', 'sign_arcade', 'sign_ferris', 'sign_coaster', 'sign_carousel', 'sign_bumper', 'sign_haunted',
              'sign_mirrors', 'sign_staff', 'sign_circus', 'sign_gifts', 'sign_ice_cream']
FAIR_POSTERS = ['poster_funfair', 'poster_circus']
FAIR_PANELS = FAIR_SIGNS + FAIR_POSTERS
FAIR = {name: column(2) for name in (
    'popcorn_cart', 'ice_cream_cart', 'prize_shelf', 'ferris_gondola_red', 'ferris_gondola_yellow', 'ferris_gondola_teal', 'ferris_gondola_purple',
    'ferris_gondola_wrecked', 'scare_figure_ghoul', 'scare_figure_clown', 'mannequin', 'costume_rack', 'mirror_panel', 'mirror_panel_broken',
    'arcade_cabinet_red', 'arcade_cabinet_teal', 'arcade_cabinet_yellow', 'claw_machine')}
FAIR.update({
    'balloon_cluster': column(3),
    'park_map_board': grid((-1, 0, 1), range(3), [0]),
    'coaster_car_red': [(0, 0, 0), (0, 0, 1)],
    'coaster_car_teal': [(0, 0, 0), (0, 0, 1)],
    'mascot_statue': grid((-1, 0, 1), range(4), (-1, 0, 1)),
    'direction_sign': grid((-1, 0, 1), range(2), [0]),
})
FAIR.update({name: [(0, 0, 0), (0, 1, 0), (0, 0, -1), (0, 1, -1)] for name in ('carousel_horse_white', 'carousel_horse_black', 'carousel_horse_brown')})
FAIR.update({name: grid((-1, 0, 1), [0], [0]) for name in FAIR_SIGNS})
FAIR.update({name: grid(range(-2, 3), range(3), [0]) for name in FAIR_POSTERS})
FAIR_HANGING = {'swing_seat': 1, 'stage_light': 1, 'ferris_gondola_red': 2, 'ferris_gondola_yellow': 2, 'ferris_gondola_teal': 2, 'ferris_gondola_purple': 2,
                'ferris_gondola_wrecked': 2}

QUAR_SIGNS = ['sign_quarantine', 'sign_checkpoint', 'sign_triage', 'sign_field_hospital', 'sign_distribution', 'sign_registration', 'sign_decon', 'sign_housing']
QUAR_POSTERS = ['poster_curfew', 'poster_zone_map']
QUAR_PANELS = QUAR_SIGNS + QUAR_POSTERS
QUAR = {name: column(2) for name in ('privacy_screen', 'privacy_screen_stained', 'patient_monitor', 'portable_toilet')}
QUAR.update({name: column(3) for name in ('portable_floodlight', 'loudspeaker_pole')})
QUAR.update({name: [(0, 0, 0), (0, 0, 1)] for name in ('camp_cot_olive', 'camp_cot_blue', 'field_bed', 'field_bed_bloody', 'exam_table')})
QUAR.update({'notice_board': grid((-1, 0, 1), range(2), [0])})
QUAR.update({name: grid((-1, 0, 1), range(2), (-1, 0, 1)) for name in ('camp_tent_olive', 'camp_tent_blue', 'camp_tent_orange')})
QUAR.update({name: grid((-1, 0, 1), [0], [0]) for name in QUAR_SIGNS})
QUAR.update({name: grid(range(-2, 3), range(3), [0]) for name in QUAR_POSTERS})

HATCH_SIGNS = ['sign_botanical', 'sign_greenhouse', 'sign_seed_vault', 'sign_plant_lab']
HATCH = {'large_brood_egg': column(2)}
HATCH.update({name: grid((-1, 0, 1), [0], [0]) for name in HATCH_SIGNS})
HATCH_HANGING = {'ceiling_growth': 1, 'hanging_tendrils': 1, 'hanging_brood_sac': 1, 'irrigation_pipe': 1}
HATCH_FULL = {'infected_soil', 'infected_grass', 'blighted_grass', 'brood_mass', 'brood_membrane', 'glowing_brood_mass', 'infected_stone', 'infected_concrete', 'infected_log',
              'bulging_infected_log', 'infected_leaves', 'withered_leaves', 'greenhouse_glass', 'overgrown_greenhouse_glass', 'greenhouse_frame'}
HATCH_WALL = ['wall_growth', 'wall_brood_eggs', 'garden_tool_rack', 'botany_board']

BLACK = {name: column(3) for name in ('stasis_pod', 'stasis_pod_empty', 'stasis_pod_broken')}
BLACK.update({'sample_cabinet': column(2), 'subject_platform': grid((-1, 0, 1), [0], (-1, 0, 1))})
BLACK_FULL = {'lab_panel', 'lab_panel_blue', 'tech_panel', 'tech_panel_dark', 'tech_panel_vent', 'tech_panel_lit', 'lab_floor', 'lab_floor_dark', 'lab_floor_accent',
              'light_panel', 'light_panel_dead', 'board_concrete', 'board_concrete_stained'}
BLACK_WALL = ['data_terminal', 'info_screen', 'info_screen_broken', 'cold_wall_light', 'service_panel']
