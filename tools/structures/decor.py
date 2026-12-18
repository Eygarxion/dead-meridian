import shapes

STEP = {'north': (0, -1), 'south': (0, 1), 'east': (1, 0), 'west': (-1, 0)}
OPP = shapes.OPPOSITE
MOD = 'deadmeridian:'

CHAIRS = {'office_chair', 'metal_chair', 'wooden_chair', 'stool', 'wheelchair'}
SEATS = {'office_chair', 'metal_chair', 'wooden_chair', 'stool', 'armchair', 'sofa', 'wooden_bench', 'metal_bench', 'wheelchair'}
TABLES = {'wooden_table', 'metal_table', 'school_desk', 'lab_bench', 'map_table', 'kitchen_counter', 'military_workbench'}
SCREENS = {'computer_monitor', 'lcd_tv', 'broken_lcd_tv', 'control_panel', 'broken_control_panel'}
CABINETS = {'locker', 'wardrobe', 'fridge', 'filing_cabinet', 'store_shelf', 'vending_machine', 'server_rack', 'radio_rack', 'stove', 'kitchen_sink',
            'toilet', 'steel_toilet', 'newspaper_box', 'mailbox', 'weapon_rack', 'ammo_crate'}
OPERATED = {'cash_register'}
LINEAR = {'barbed_wire'}
WALL_BACKED = {'claw_marks', 'sign_quarantine', 'sign_checkpoint', 'sign_triage', 'sign_field_hospital', 'sign_distribution', 'sign_registration', 'sign_decon', 'sign_housing', 'poster_curfew', 'poster_zone_map', 'mask_wall', 'bulb_string', 'bulb_string_dead', 'bunting', 'sign_tickets', 'sign_snacks', 'sign_prizes', 'sign_arcade', 'sign_ferris', 'sign_coaster', 'sign_carousel', 'sign_bumper', 'sign_haunted', 'sign_mirrors', 'sign_staff', 'sign_circus', 'sign_gifts', 'sign_ice_cream', 'poster_funfair', 'poster_circus', 'wooden_barricade', 'keycard_reader', 'weapon_rack', 'security_camera', 'chalkboard', 'tally_marks', 'biohazard_sign', 'radiation_sign',
               'poster_cola', 'poster_evacuate', 'poster_helcar', 'poster_insurance', 'sign_bank', 'sign_cafe', 'sign_diner', 'sign_hardware', 'sign_hotel',
               'sign_market', 'sign_pharmacy', 'sign_police', 'banner_quarantine', 'banner_biohazard', 'emergency_lamp', 'wall_light',
               'level_sign_1', 'level_sign_2', 'level_sign_3', 'industrial_fan', 'hazard_sign', 'corpse_sitting', 'corpse_slumped_doctor', 'corpse_inmate', 'corpse_hazmat',
               'corpse_soldier_sitting'}
CEILING = {'ceiling_lamp', 'flickering_lamp'}
FLAT = ('_carpet', 'blood_pool', 'blood_splatter', 'broken_glass', 'scattered_papers', 'shell_casings', 'dead_leaves', 'debris')
RAILS = ('_wall', '_fence', 'iron_bars', 'glass_pane', 'sandbag', 'concrete_barrier')

RULES = {}
for group, rule in ((SEATS, 'seat'), (SCREENS, 'screen'), (CABINETS, 'cabinet'), (OPERATED, 'operated'), (LINEAR, 'linear'), (WALL_BACKED, 'wall'), (CEILING, 'ceiling')):
    for name in group:
        RULES[name] = rule


def mod_short(name):
    return name[len(MOD):] if name and name.startswith(MOD) else None


def free(block):
    if block is None:
        return True
    s = shapes.short(block[0])
    return s in ('air', 'cave_air', 'short_grass', 'fern', 'cobweb', 'vine', 'light') or s.endswith(FLAT)


def solid(block):
    return block is not None and shapes.full_cube(block[0], block[1])


def desk(blocks, x, y, z):
    here = blocks.get((x, y, z))
    if here is None:
        return 0
    s = mod_short(here[0])
    above = blocks.get((x, y + 1, z))
    on_top = mod_short(above[0]) if above else None
    if s in TABLES:
        return 2 if on_top in SCREENS or on_top in OPERATED else 1
    if solid(here) and on_top in SCREENS:
        return 2
    return 0


def open_run(blocks, x, y, z, d, limit=12):
    dx, dz = STEP[d]
    n = 0
    while n < limit and free(blocks.get((x + dx * (n + 1), y, z + dz * (n + 1)))) and free(blocks.get((x + dx * (n + 1), y + 1, z + dz * (n + 1)))):
        n += 1
    return n


def wanted(blocks, pos, block):
    x, y, z = pos
    s = mod_short(block[0])
    rule = RULES.get(s)
    facing = block[1].get('facing')
    if rule is None or facing is None or block[1].get('half') == 'upper' or 'part' in block[1]:
        return None
    if rule == 'seat':
        if s not in CHAIRS:
            return None
        scores = {d: desk(blocks, x + dx, y, z + dz) for d, (dx, dz) in STEP.items()}
        best = max(scores.values())
        if best == 0 or scores[facing] == best:
            return None
        return [d for d in STEP if scores[d] == best][0]
    if rule == 'screen':
        seats = {}
        for d, (dx, dz) in STEP.items():
            for dist in (1, 2):
                for dy in (0, -1):
                    other = blocks.get((x + dx * dist, y + dy, z + dz * dist))
                    if other and mod_short(other[0]) in SEATS:
                        seats.setdefault(d, dist)
        if seats:
            best = min(seats, key=seats.get)
            return None if seats.get(facing) == seats[best] else best
        if not free(blocks.get((x + STEP[facing][0], y, z + STEP[facing][1]))):
            runs = {d: open_run(blocks, x, y - 1 if s == 'computer_monitor' else y, z, d) for d in STEP}
            best = max(runs, key=runs.get)
            return best if runs[best] > 0 else None
        return None
    if rule == 'operated':
        runs = {d: open_run(blocks, x, y - 1, z, d) for d in STEP}
        usable = {d: n for d, n in runs.items() if n > 0}
        if not usable:
            return None
        staff = min(usable, key=usable.get)
        return None if usable.get(facing) == usable[staff] else staff
    if rule == 'cabinet':
        dx, dz = STEP[facing]
        if free(blocks.get((x + dx, y, z + dz))):
            return None
        options = [d for d, (ox, oz) in STEP.items() if free(blocks.get((x + ox, y, z + oz))) and solid(blocks.get((x - ox, y, z - oz)))]
        if len(options) == 1:
            return options[0]
        loose = [d for d, (ox, oz) in STEP.items() if free(blocks.get((x + ox, y, z + oz)))]
        return loose[0] if len(loose) == 1 else None
    if rule == 'linear':
        def line(px, pz):
            score = 0
            for k in (1, 2, -1, -2):
                w = 2 if abs(k) == 1 else 1
                side = blocks.get((x + px * k, y, z + pz * k))
                if side and mod_short(side[0]) == s:
                    score += 2 * w
                below = blocks.get((x + px * k, y - 1, z + pz * k))
                if below and (solid(below) or shapes.short(below[0]).endswith(RAILS)):
                    score += w
            return score
        along_x, along_z = line(1, 0), line(0, 1)
        if along_x == along_z:
            return None
        want = ('north', 'south') if along_x > along_z else ('east', 'west')
        return None if facing in want else want[0]
    return None


def problems(blocks):
    out = []
    for pos, block in blocks.items():
        s = mod_short(block[0])
        rule = RULES.get(s)
        if rule is None:
            continue
        x, y, z = pos
        facing = block[1].get('facing')
        turn = wanted(blocks, pos, block)
        if turn:
            out.append((pos, s, 'facing', facing, turn))
        if rule == 'wall' and facing in STEP:
            dx, dz = STEP[OPP[facing]]
            if not solid(blocks.get((x + dx, y, z + dz))) and s != 'wooden_barricade' and s != 'security_camera':
                out.append((pos, s, 'support', facing, None))
        if rule == 'ceiling' and not solid(blocks.get((x, y + 1, z))):
            out.append((pos, s, 'support', 'up', None))
        if rule in ('seat', 'cabinet', 'operated') and block[1].get('half') != 'upper' and 'part' not in block[1] and free(blocks.get((x, y - 1, z))) and y > 0:
            out.append((pos, s, 'floating', facing, None))
    return out


def orient(blocks):
    turned = 0
    for pos, block in list(blocks.items()):
        turn = wanted(blocks, pos, block)
        if not turn:
            continue
        name, props = block
        blocks[pos] = (name, dict(props, facing=turn))
        x, y, z = pos
        above = blocks.get((x, y + 1, z))
        if above and above[0] == name and above[1].get('half') == 'upper':
            blocks[(x, y + 1, z)] = (name, dict(above[1], facing=turn))
        turned += 1
    return turned
