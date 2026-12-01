"""Dry run of the three steps on synthetic tables. No measured file is opened here.

The tables are written to a temporary folder with the measured seven-column format, label layout
and exp(+i w t) storage: a nested target under the 2005 ``labels`` rule and a single rod under the
2001 ``cc_csi`` rule, each with a known complex gain on both field columns and 1% noise per view.
"""
import json
import shutil

import prepare_incident  # first: pins BLAS threads before numpy loads
import fit_training_views
import score_heldout_views
import circle_models as C
import measured_rows as M

import numpy as np
import pytest

HOST = dict(centre=np.array([1., -2.])*1e-3, radius=40e-3, permittivity=1.45)
CORE = dict(centre=HOST['centre']+np.array([-3., 4.])*1e-3, radius=15.5e-3, permittivity=3.)
ROD = dict(centre=np.array([0., 30.])*1e-3, radius=15e-3, permittivity=3.)
NOISE, SEED = 0.01, 20261201
VOLATILE = ('inputs', 'timing', 'provenance')


def nested_field(k, sources, receivers):
    return C.nested.scattered_field(HOST['centre'], HOST['radius'], HOST['permittivity'], CORE['centre'],
                                    CORE['radius'], CORE['permittivity'], k, sources, receivers)


def rod_field(k, sources, receivers):
    return C.rods.scattered_field([ROD['centre']], [ROD['radius']], [ROD['permittivity']], k, sources, receivers)


def write_table(path, dataset, rule, frequencies, scattered_field, gains, rng):
    """One synthetic table in the measured row order: source, receiver slot, then frequency.

    gains[ghz] is one complex number (2005) or one per source (2001). Both stored columns carry it."""
    spec = M.DATASETS[dataset]
    views, ring = spec['views'], spec['ring']
    sources, receivers = M.positions_m(dataset, rule)
    if dataset == 'foam':   # relative label angles 60..300 degrees, receiver label ascending in the file
        slots = [sorted((45*s+angle) % ring for angle in range(60, 301)) for s in range(views)]
    else:                   # row j of block s has receiver label (2s + 12 + j) mod 72 + 1
        slots = [[(2*s+12+j) % ring for j in range(spec['receivers'])] for s in range(views)]
    stored = {}
    for ghz in frequencies:
        k = M.wavenumber(ghz)
        clean = scattered_field(k, sources, receivers)
        gain = np.broadcast_to(gains[ghz], (views,))
        if dataset == 'foam':   # one empty-scene scan copied to every view, as in the measured file
            scan = M.unit_field(k, np.linalg.norm(receivers-sources[0], axis=1))
            incident = np.array([scan[(np.arange(ring)-45*s) % ring] for s in range(views)])
        else:
            incident = M.unit_field(k, np.linalg.norm(receivers[None, :]-sources[:, None], axis=-1))
        for s in range(views):
            field = clean[s, slots[s]]
            noise = rng.standard_normal(len(field))+1j*rng.standard_normal(len(field))
            noise *= NOISE*np.linalg.norm(field)/np.linalg.norm(noise)
            total = gain[s]*(field+noise+incident[s, slots[s]])
            stored[ghz, s] = np.conj(total), np.conj(gain[s]*incident[s, slots[s]])   # exp(+i w t) storage
    lines = []
    for s in range(views):
        for j, slot in enumerate(slots[s]):
            for ghz in frequencies:
                total, incident = (values[j] for values in stored[ghz, s])
                lines.append(f'{s+1} {slot+1} {ghz:.1f} {total.real:.15e} {total.imag:.15e} '
                             f'{incident.real:.15e} {incident.imag:.15e}')
    path.write_text('\n'.join(lines)+'\n')


def seal(source, target, heldout):
    """A copy whose total-field columns on held-out views cannot be parsed as numbers."""
    lines = []
    for line in source.read_text().splitlines():
        tokens = line.split()
        if int(tokens[0]) in heldout:
            tokens[3:5] = ['sealed', 'sealed']
        lines.append(' '.join(tokens))
    target.write_text('\n'.join(lines)+'\n')


def read(path):
    return json.loads(path.read_text())


@pytest.fixture(scope='module')
def dry(tmp_path_factory):
    root = tmp_path_factory.mktemp('dry_run')
    rng = np.random.default_rng(SEED)
    foam, rod = root/'synthetic_foam.txt', root/'synthetic_rod.txt'
    foam_gains = {2.: 0.7*np.exp(0.4j), 5.: 1.3*np.exp(-1.1j)}
    rod_gains = {ghz: (0.5+rng.random(36))*np.exp(2j*np.pi*rng.random(36)) for ghz in (1., 5.)}
    write_table(foam, 'foam', 'labels', (2., 5.), nested_field, foam_gains, rng)
    write_table(rod, 'rod', 'cc_csi', (1., 5.), rod_field, rod_gains, rng)
    codes = (prepare_incident.run(root/'incident', foam, rod),
             fit_training_views.run(root/'incident', root/'fits', foam, rod),
             score_heldout_views.run(root/'fits', root/'scores', foam, rod))
    return dict(root=root, foam=foam, rod=rod, foam_gains=foam_gains, rod_gains=rod_gains, codes=codes,
                summary=read(root/'incident/summary.json'), endpoints=read(root/'fits/endpoints.json'),
                scores=read(root/'scores/scores.json'))


def test_three_steps_complete(dry):
    assert dry['codes'] == (0, 0, 0)
    assert dry['summary']['status'] == 'completed' and dry['summary']['checks_pass']
    assert dry['endpoints']['status'] == 'frozen' and len(dry['endpoints']['fits']) == 9
    assert dry['scores']['status'] == 'completed'
    assert all(dry['summary']['files'][name]['substitute_table'] for name in ('foam', 'rod'))
    fits = dry['endpoints']['fits']
    assert list(fits) == [f'{objective}__{target}__{model}' for objective, target in fit_training_views.FITS
                          for model in C.MODELS]
    for name in fits:
        record = read(dry['root']/'fits'/f'{name}.json')
        one_view, two_stages = name.startswith('one_view'), name in ('main__foam__disk', 'main__rod__disk')
        assert record['training_views'] == ([1] if one_view else list(M.DATASETS[record['target']]['training']))
        assert all(stage['views'] == record['training_views'] for stage in record['stages'])
        lowest = M.DATASETS[record['target']]['lowest_ghz']
        assert [stage['frequency_ghz'] for stage in record['stages']] == ([lowest, 5.] if two_stages else [5.])
        assert record['tables_evaluated']['optimizer'] < record['tables_evaluated']['work_cap'] == 1500
    with pytest.raises(FileExistsError):      # neither the freeze nor the scores are ever overwritten
        fit_training_views.run(dry['root']/'incident', dry['root']/'fits', dry['foam'], dry['rod'])
    with pytest.raises(FileExistsError):
        score_heldout_views.run(dry['root']/'fits', dry['root']/'scores', dry['foam'], dry['rod'])


def test_incident_step_finds_the_generating_rule_convention_and_gains(dry):
    summary = dry['summary']
    assert summary['layout']['foam']['chosen'] == 'labels' and summary['layout']['rod']['chosen'] == 'cc_csi'
    assert not summary['layout']['foam']['tie'] and not summary['layout']['rod']['tie']
    for name in ('foam', 'rod'):
        assert summary['files'][name]['row_check']['passes']
        convention, rule = summary['time_convention'][name], summary['layout'][name]['chosen']
        assert convention['passes'] and all(convention['conjugation_fits_better'][rule].values())
        assert all(value < 1e-10 for value in convention['incident_misfit_conjugated'][rule].values())
        assert all(value > .5 for value in convention['incident_misfit_not_conjugated'][rule].values())
    assert summary['calibration']['foam']['incident_identical_across_views']
    for ghz, gain in dry['foam_gains'].items():
        factor = M.unpair(summary['calibration']['foam']['factors']['labels'][M.ghz_key(ghz)])
        assert abs(factor-gain) <= 1e-10*abs(gain)
    for ghz, gains in dry['rod_gains'].items():
        stored = summary['calibration']['rod']['factors']['cc_csi'][M.ghz_key(ghz)]
        factors = np.array([M.unpair(stored[str(view)]) for view in range(1, 37)])
        assert np.all(np.abs(factors-gains) <= 1e-10*np.abs(gains))


def test_swapped_pairs_level_and_mismatch(dry):
    swaps = dry['summary']['training_swap_pairs']
    assert swaps['pairs'] == 11 and swaps['layout_rule'] == 'labels' and swaps['views'] == [1, 2, 4, 5, 7, 8]
    assert NOISE/2 <= swaps['sigma'] <= 2*NOISE
    assert swaps['actual_swaps'] and swaps['largest_mismatch_mm'] == 0 and swaps['largest_mismatch_deg'] == 0
    assert set(swaps['total_field_views_read']) <= {1, 2, 4, 5, 7, 8}
    table = M.Table('foam', dry['foam'])
    other = M.swap_mismatch(table, M.swap_pairs(table, 5., (1, 2, 4, 5, 7, 8)), 'cc_csi')
    assert len(other) == 11 and all(angle == 0.5 for pair in other for angle in pair['angle_deg'])
    assert all(distance == pytest.approx(2e3*M.CC_CSI_FOAM_RADIUS_M*np.sin(np.radians(.25)))
               for pair in other for distance in pair['distance_mm'])


def test_layout_rules_match_the_protocol_table():
    def at(deg, radius):
        return radius*np.array([np.cos(np.radians(deg)), np.sin(np.radians(deg))])
    wide = 1.67+0.20066/0.6964/2
    cases = [('foam', 'labels', 3, 91, at(90., 1.67), at(90., 1.67)),
             ('foam', 'labels', 8, 360, at(315., 1.67), at(359., 1.67)),
             ('foam', 'cc_csi', 1, 360, at(.5, wide), at(360., wide)),
             ('foam', 'cc_csi', 8, 1, at(315.5, wide), at(1., wide)),
             ('rod', 'labels', 36, 72, at(350., .72), at(355., .76)),
             ('rod', 'cc_csi', 1, 2, at(-2.5, .72), at(5., .76))]
    for dataset, rule, view, receiver, source_at, receiver_at in cases:
        sources, receivers = M.positions_m(dataset, rule)
        assert np.allclose(sources[view-1], source_at, rtol=0, atol=1e-14)
        assert np.allclose(receivers[receiver-1], receiver_at, rtol=0, atol=1e-14)
    assert wide == pytest.approx(1.814, abs=1e-3)
    with pytest.raises(ValueError):
        M.positions_m('foam', 'other')


def test_rod_reader_matches_the_existing_2001_reader(dry):
    """Same factors and calibrated data as csi_data.read_table, on the synthetic rod table."""
    import csi_data as D
    mask, frequencies, _ = D.read_table(dry['rod'])
    table, views = M.Table('rod', dry['rod']), tuple(range(1, 37))
    for entry in frequencies:
        ghz = entry.frequency_hz/1e9
        factors = M.calibration(table, ghz, 'cc_csi')
        rows = M.select_rows(table, ghz, views, allowed_views=views, rule='cc_csi', factors=factors)
        order = np.argsort([(key[2]-1)*72+key[3]-1 for key in rows.keys], kind='stable')
        assert np.array_equal(np.array([factors[view] for view in views]), entry.factors)
        assert np.array_equal(rows.data[order], entry.data) and rows.wavenumber == entry.k_m
        assert np.array_equal(rows.sources, D.source_positions_m())


def test_tie_rule_goes_to_the_declared_default():
    assert M.choose_rule(dict(labels=.1000, cc_csi=.1005), 'cc_csi')['chosen'] == 'cc_csi'
    assert M.choose_rule(dict(labels=.1005, cc_csi=.1000), 'labels')['chosen'] == 'labels'
    assert M.choose_rule(dict(labels=.2, cc_csi=.1), 'labels') == dict(
        chosen='cc_csi', tie=False, tie_rule='labels', why='cc_csi has the smaller incident misfit')
    assert M.choose_rule(dict(labels=0., cc_csi=0.), 'cc_csi')['tie']


def test_offset_core_fit_recovers_the_synthetic_truth(dry):
    fit = dry['endpoints']['fits']['main__foam__offset_core']
    circles = C.circles('offset_core', C.vector('offset_core', fit['endpoint']))
    assert np.linalg.norm(circles['centre']-HOST['centre']) <= 0.5e-3
    assert np.linalg.norm(circles['core_centre']-CORE['centre']) <= 0.5e-3
    assert abs(circles['radius']-HOST['radius']) <= 0.5e-3 and abs(circles['core_radius']-CORE['radius']) <= 0.5e-3
    assert abs(circles['permittivity']-HOST['permittivity']) <= 0.03*HOST['permittivity']
    assert abs(circles['core_permittivity']-CORE['permittivity']) <= 0.03*CORE['permittivity']
    assert fit['fit_checks'] == dict(fit_ok=True, bounds_ok=True, adequate=True, effective_family='offset_core')


def test_core_of_host_material_is_the_plain_disk(dry):
    table, summary = M.Table('foam', dry['foam']), dry['summary']
    rows = M.select_rows(table, 5., (1, 2), allowed_views=table.spec['training'], rule='labels',
                         factors=M.stored_factors(summary, 'foam', 5., (1, 2)))
    disk = C.vector('disk', C.CENTRED_START)
    core = C.start_of('centred_core', disk)
    assert core.tolist() == [0., 0., 30., 2., .35, 2.]
    assert C.start_of('offset_core', core).tolist() == [0., 0., 30., 2., .35, 2., 0., 0.]
    plain = C.predict('disk', disk, rows)
    assert np.linalg.norm(C.predict('centred_core', core, rows)-plain) <= 1e-10*np.linalg.norm(plain)
    assert C.collapse('centred_core', core, rows)['core_as_host'] == 0
    assert C.effective_family('offset_core', dict(core_as_host=.5, core_centred=.001)) == 'centred_core'
    assert C.effective_family('offset_core', dict(core_as_host=.001, core_centred=.5)) == 'disk'


def test_selector_refuses_a_heldout_view(dry):
    table, summary = M.Table('foam', dry['foam']), dry['summary']
    training = table.spec['training']
    for views in ((3,), (1, 6), (1, 2, 3, 4, 5, 6, 7, 8)):
        with pytest.raises(M.ViewNotAllowed):
            M.select_rows(table, 5., views, allowed_views=training, rule='labels',
                          factors=M.stored_factors(summary, 'foam', 5., views))
    with pytest.raises(M.ViewNotAllowed):
        table.total(table.rows(5., (3,)), training)
    assert table.read == dict(incident=set(), total=set())      # nothing was parsed by the refused calls
    rows = M.select_rows(table, 5., (1,), allowed_views=training, rule='labels',
                         factors=M.stored_factors(summary, 'foam', 5., (1,)))
    assert len(rows.keys) == 241 and rows.keys[0] == ('FoamDielIntTM', 5e9, 1, 61)
    assert table.read == dict(incident={1}, total={1})


def test_fits_never_read_heldout_rows(dry, tmp_path):
    """Fits on copies whose held-out total fields are unparseable give the same records."""
    foam, rod = tmp_path/'sealed_foam.txt', tmp_path/'sealed_rod.txt'
    seal(dry['foam'], foam, M.DATASETS['foam']['heldout'])
    seal(dry['rod'], rod, M.DATASETS['rod']['heldout'])
    assert prepare_incident.run(tmp_path/'incident', foam, rod) == 0
    assert fit_training_views.run(tmp_path/'incident', tmp_path/'fits', foam, rod) == 0
    for name, entry in dry['endpoints']['fits'].items():
        records = [read(folder/entry['record']) for folder in (dry['root']/'fits', tmp_path/'fits')]
        for record in records:
            for key in VOLATILE:
                record.pop(key)
        assert json.dumps(records[0], sort_keys=True) == json.dumps(records[1], sort_keys=True), name
    for parsed in dry['endpoints']['field_values_parsed'].values():
        assert not parsed['heldout_field_values_parsed']
        assert not set(parsed['heldout_views']) & set(parsed['total_field_views']+parsed['incident_field_views'])
    # the scoring step does need those rows: on the sealed copies it fails, after the hashes passed
    assert score_heldout_views.run(tmp_path/'fits', tmp_path/'scores', foam, rod) == 1
    failed = read(tmp_path/'scores/scores.json')
    assert failed['status'] == 'failed' and failed['heldout_rows_opened'] and 'sealed' in failed['error']['message']


def test_scoring_refuses_when_a_hash_differs(dry, tmp_path):
    for case in ('record', 'manifest', 'summary'):
        fits = tmp_path/case/'fits'
        shutil.copytree(dry['root']/'fits', fits)
        if case == 'record':      # a fit record edited after the freeze
            path = fits/'main__foam__disk.json'
            path.write_text(path.read_text().replace('"model": "disk"', '"model": "disk" '))
        elif case == 'manifest':  # an endpoint edited in the freeze itself
            manifest = read(fits/'endpoints.json')
            manifest['fits']['main__rod__disk']['endpoint']['radius_mm'] += 1e-6
            (fits/'endpoints.json').write_text(json.dumps(manifest))
        else:                     # the freeze points at a different step 1 summary
            manifest = read(fits/'endpoints.json')
            changed = tmp_path/'summary.json'
            changed.write_text((dry['root']/'incident/summary.json').read_text()+'\n')
            manifest['incident_summary']['path'] = str(changed)
            (fits/'endpoints.json').write_text(json.dumps(manifest))
        assert score_heldout_views.run(fits, tmp_path/case/'scores', dry['foam'], dry['rod']) == 1
        failed = read(tmp_path/case/'scores/scores.json')
        assert failed['status'] == 'failed' and not failed['heldout_rows_opened']
        assert 'individual_gains' not in failed
    other = tmp_path/'other_rod.txt'
    other.write_text(dry['rod'].read_text()+'\n')
    assert score_heldout_views.run(dry['root']/'fits', tmp_path/'table/scores', dry['foam'], other) == 1
    assert not read(tmp_path/'table/scores/scores.json')['heldout_rows_opened']


def test_four_readings_in_order(dry):
    scores = dry['scores']
    readings = ['individual_gains', 'headline', 'conditional_arithmetic', 'control_stress_test']
    assert [key for key in scores if key in readings] == readings
    assert set(scores['individual_gains']) == {'main__foam', 'main__rod', 'one_view__foam'}
    for name, entry in scores['individual_gains'].items():
        assert entry['heldout_views'] == ([10, 23] if name == 'main__rod' else [3, 6])
        assert len(entry['gains']) == 6 and len(entry['errors']) == 6
        assert all(row['gain'] == row['error_simple']-row['error_rich'] for row in entry['gains'])


def test_headline_is_unresolved_without_a_margin(dry):
    headline = dry['scores']['headline']
    for name in ('main__foam', 'main__rod'):
        assert headline[name]['status'] == 'unresolved' and headline[name]['selected'] is None
        assert all(view['min_gain'] is None and view['uncertainty'] is None
                   for pair in headline[name]['pairs'] for view in pair['views'])
        assert any('control' in reason for reason in headline[name]['reasons'])
        assert sum('minimum gain' in reason for reason in headline[name]['reasons']) == 3


def test_conditional_arithmetic_clears_core_and_offset_on_the_synthetic_target(dry):
    conditional = dry['scores']['conditional_arithmetic']
    assert conditional['label'].startswith('NOT A VERDICT')
    main = conditional['main__foam']
    assert len(main['table']) == 6 and all(row['clears'] for row in main['table'])
    assert all(row['min_gain'] == 0.01 and row['uncertainty'] == 2*row['std_gain'] > 0 for row in main['table'])
    assert [(p['simple'], p['rich'], p['clears_on_every_view']) for p in main['pairs']] == [
        ('disk', 'centred_core', True), ('centred_core', 'offset_core', True), ('disk', 'offset_core', True)]
    # the recorded rule output agrees with the plain table, pair by pair and view by view
    for pair in main['rule_output']['pairs']:
        for view in pair['views']:
            row = next(r for r in main['table'] if (r['simple'], r['rich'], r['view']) == (pair['left'], pair['right'], view['view'][2]))
            assert view['gain'] == pytest.approx(row['gain'], abs=1e-12) and view['uncertainty'] == row['uncertainty']
    one_view = conditional['one_view__foam']
    assert 'rule_output' not in one_view and 'control' not in one_view and len(one_view['table']) == 6


def test_uncertainty_follows_the_declared_formula(dry):
    """One row of the conditional table, recomputed here from the frozen endpoints."""
    table, summary, fits = M.Table('foam', dry['foam']), dry['summary'], dry['endpoints']['fits']
    heldout, sigma = table.spec['heldout'], dry['summary']['training_swap_pairs']['sigma']
    rows = M.select_rows(table, 5., heldout, allowed_views=heldout, rule='labels',
                         factors=M.stored_factors(summary, 'foam', 5., heldout))
    index = rows.by_view()[6]
    observed = rows.data[index]
    simple, rich = (C.predict(model, C.vector(model, fits[f'main__foam__{model}']['endpoint']), rows)[index]
                    for model in ('centred_core', 'offset_core'))
    errors = [np.linalg.norm(field-observed)/np.linalg.norm(observed) for field in (simple, rich)]
    std = (np.sqrt(2)*sigma*np.linalg.norm(simple-rich)
           / (np.sqrt(len(index))*np.linalg.norm(observed)*(errors[0]+errors[1])))
    row = next(r for r in dry['scores']['conditional_arithmetic']['main__foam']['table']
               if (r['simple'], r['rich'], r['view']) == ('centred_core', 'offset_core', 6))
    assert row['n_rows'] == 241 and row['gain'] == pytest.approx(errors[0]-errors[1], rel=1e-12)
    assert row['uncertainty'] == pytest.approx(2*std, rel=1e-12)
    assert row['clears'] == (row['gain']-row['uncertainty'] > row['min_gain'])


def test_plain_table_arithmetic_by_hand():
    from types import SimpleNamespace
    rows = SimpleNamespace(data=np.array([1., 1., 2., 2.], complex),
                           by_view=lambda: {7: np.array([0, 1]), 9: np.array([2, 3])})
    fields = dict(disk=np.array([1.3, 1., 2., 2.4]), centred_core=np.array([1.1, 1., 2., 2.4]))
    first, second = score_heldout_views.plain_table(rows, fields, sigma=.05)   # no offset_core: one pair
    assert (first['simple'], first['rich'], first['view'], first['n_rows']) == ('disk', 'centred_core', 7, 2)
    assert first['error_simple'] == pytest.approx(.3/np.sqrt(2)) and first['error_rich'] == pytest.approx(.1/np.sqrt(2))
    assert first['gain'] == pytest.approx(.2/np.sqrt(2)) and first['std_gain'] == pytest.approx(.025)
    assert first['uncertainty'] == pytest.approx(.05) and first['clears'] is True
    assert second['gain'] == 0 and second['uncertainty'] == 0 and second['clears'] is False
    assert score_heldout_views.plain_table(rows, fields, sigma=.14)[0]['clears'] is False   # .1414 - .14 < .01
    assert score_heldout_views.plain_table(rows, fields)[0]['uncertainty'] == 0
    margins = score_heldout_views.margins_from([dict(first, view=7)], SimpleNamespace(keys=[('a', 5e9, 7, 1)]))
    assert margins == {('disk', 'centred_core'): {('a', 5e9, 7): dict(min_gain=.01, uncertainty=first['uncertainty'])}}


def test_control_stress_test_invents_no_core_on_the_synthetic_rod(dry):
    stress = dry['scores']['control_stress_test']
    assert stress['invents_cores'] is False
    assert all(row['uncertainty'] == 0 and row['min_gain'] == 0.01 for row in stress['table'])
    assert not any(pair['clears_on_every_view'] for pair in stress['pairs'])
    assert not any(pair['status'] == 'richer_supported' for pair in stress['rule_output']['pairs'])
    control = dry['scores']['conditional_arithmetic']['main__foam']['control']
    assert control is (True if stress['control_fits_clean'] else None)


def test_no_verdict_wording_for_the_nested_target_outside_the_conditional_block(dry):
    scores = dict(dry['scores'])
    scores.pop('conditional_arithmetic')
    scores.pop('control_stress_test')        # the rod's own block
    scores.pop('provenance')
    text = json.dumps(scores).lower()
    log = (dry['root']/'scores/run.log').read_text().lower()
    gains = (dry['root']/'scores/gains.csv').read_text().lower()
    for word in ('supported', 'affirmed'):
        assert word not in text and word not in log and word not in gains


def test_work_cap_stops_a_fit_and_keeps_it(dry):
    table, summary = M.Table('foam', dry['foam']), dry['summary']
    rows = M.select_rows(table, 5., (1,), allowed_views=table.spec['training'], rule='labels',
                         factors=M.stored_factors(summary, 'foam', 5., (1,)))
    fit, _ = fit_training_views.fit_model('disk', C.start_of('disk'), [rows], work_cap=7)
    assert fit['tables_evaluated']['optimizer'] == 7 and fit['tables_evaluated']['work_cap_met']
    assert fit['fit_checks']['fit_ok'] is False and fit['fit_checks']['adequate'] is False
    assert fit['stages'][0]['solver_status'] is None and fit['endpoint'] is not None
    assert fit['stages'][0]['relative_residual_end'] <= fit['stages'][0]['relative_residual_start']
