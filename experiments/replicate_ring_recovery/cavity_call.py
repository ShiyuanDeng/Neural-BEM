"""Apply the prespecified Activity 16 cavity rule to two anonymous fitted endpoints."""


def make_call(outer, nested):
    materials = nested.get('materials', {})
    core, host = materials.get('core'), materials.get('host')
    inner = next((curve for curve in nested.get('interfaces', []) if curve['interface'] == 'inner'), {})
    radius, area = inner.get('equal_area_radius_m'), inner.get('enclosed_area_m2')
    clearance = nested.get('clearance') or {}
    outer_held = outer.get('held_back_relative_residual')
    nested_held = nested.get('held_back_relative_residual')
    gain = outer_held - nested_held if outer_held is not None and nested_held is not None else None
    ratio = (core - 1) / (host - 1) if host is not None and host > 1 and core is not None else None
    margins = {
        'core_ceiling': 1.15 - core if core is not None else None,
        'host_above_background': host - 1 if host is not None else None,
        'half_host_minus_core_contrast': 0.5*(host-1) - (core-1) if None not in (core, host) else None,
        'positive_inner_area_m2': area,
        'minimum_inner_radius_m': radius - 0.10 if radius is not None else None,
        'clearance_slack_m': clearance.get('slack_m'),
        'absolute_held_back_gain': gain - 0.02 if gain is not None else None,
        'relative_held_back_gain': gain - 0.10*outer_held if gain is not None else None,
    }
    failures = []
    for family, endpoint in [('outer_only', outer), ('outer_plus_nested', nested)]:
        if not endpoint['usable']:
            failures.append(f"{family} unavailable ({endpoint['reason']})")
    if not nested.get('valid_enclosure', False):
        failures.append('valid enclosed inner wall unavailable')
    inclusive = {'core_ceiling', 'minimum_inner_radius_m'}
    for name, margin in margins.items():
        if margin is None:
            failures.append(f'{name} unavailable')
        elif not (margin >= 0 if name in inclusive else margin > 0):
            failures.append(f'{name} failed')
    cavity = not failures
    chosen = nested if cavity else outer
    return dict(cavity=cavity, signed_call='YES' if cavity else 'NO',
                reason='; '.join(failures) if failures else 'all cavity criteria passed',
                core=core, host=host, core_to_host_contrast_ratio=ratio,
                valid_enclosure=nested.get('valid_enclosure'), inner_equal_area_radius_m=radius,
                inner_area_m2=area, clearance=clearance or None, outer_held=outer_held,
                nested_held=nested_held, gain=gain, margins=margins,
                selected_topology='outer_plus_nested' if cavity else 'outer_only',
                selection_status='selected' if chosen['usable'] else 'failed',
                selected_map=chosen.get('map') if chosen['usable'] else None,
                selected_map_sha256=chosen.get('map_sha256') if chosen['usable'] else None)
