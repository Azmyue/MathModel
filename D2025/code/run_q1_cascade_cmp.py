# -*- coding: utf-8 -*-
"""Compare static vs cascade fill for CUMCM 2025 D 问题1; export cascade xlsx + json."""
import os, sys, json
import numpy as np

CODE = '/mnt/data20g/math-modeling/D2025/code'
SRC = '/mnt/data20g/math-modeling/source-materials/CUMCM2025Problems/D题/附件/'
OUT = '/mnt/data20g/math-modeling/D2025/results'
sys.path.insert(0, CODE)

from flood_core import Mine, Q_IN, B_W, H_H, H0
from solve_all import export_flood

A1 = (5349.03, 4931.90, 10.00)
A2 = (4143.12, 4376.28, 6.33)


def stats_fill(arr, wet):
    vals = arr[wet]
    fin = vals[np.isfinite(vals)]
    if len(fin) == 0:
        return dict(min_min=None, med_min=None, max_min=None, max_days=None,
                    n_finite=0, n_inf=int(wet.sum()))
    return dict(
        min_min=float(np.min(fin) / 60.0),
        med_min=float(np.median(fin) / 60.0),
        max_min=float(np.max(fin) / 60.0),
        max_days=float(np.max(fin) / 86400.0),
        n_finite=int(len(fin)),
        n_inf=int((~np.isfinite(vals)).sum()),
    )


def mine2_sill(mine, sim):
    t_node = sim['t_node']
    wet_n = np.isfinite(t_node)
    dry_z = []
    dry_ids = []
    for n in range(len(mine.ids)):
        if not wet_n[n]:
            continue
        for e in mine.adj[n]:
            o = mine.other(int(e), n)
            if not wet_n[o]:
                dry_z.append(float(mine.P[o, 2]))
                dry_ids.append(mine.ids[o])
    if not dry_z:
        sill = None
        sill_id = None
    else:
        j = int(np.argmin(dry_z))
        sill = dry_z[j]
        sill_id = dry_ids[j]

    wet_e = sim['wet']
    V_gap = float(sum(mine.gap_volume(e) for e in range(len(mine.u)) if wet_e[e]))
    V_to_sill = 0.0
    if sill is not None:
        for e in range(len(mine.u)):
            if not wet_e[e]:
                continue
            zu = float(mine.P[int(mine.u[e]), 2])
            zv = float(mine.P[int(mine.v[e]), 2])
            z_lo = min(zu, zv)
            depth_cap = max(0.0, min(H_H, max(0.0, sill - z_lo)) - H0)
            V_to_sill += B_W * mine.L[e] * depth_cap
    t_gap_days = V_gap / Q_IN / 86400.0
    t_sill_days = (V_to_sill / Q_IN / 86400.0) if sill is not None else None
    wet_z = mine.P[wet_n, 2] if wet_n.any() else np.array([])
    return {
        'sill_z_m': sill,
        'sill_node_id': sill_id,
        'n_dry_neighbor_candidates': len(dry_z),
        'wet_node_z_min': float(wet_z.min()) if len(wet_z) else None,
        'wet_node_z_max': float(wet_z.max()) if len(wet_z) else None,
        'V_gap_wet_m3': V_gap,
        't_gap_over_Q_days': t_gap_days,
        'V_to_sill_m3': V_to_sill,
        't_to_sill_days': t_sill_days,
        'note': 'sill=min z of dry neighbors of wet nodes; overflow NOT simulated',
    }


def run_one(mk, A):
    mine = Mine(SRC + f'附件{mk}.xlsx')
    eA, sA = mine.snap(A)
    sim = mine.simulate([(eA, sA, 0.0)])
    wet = sim['wet']
    t_node = sim['t_node']
    tn = t_node[np.isfinite(t_node)]
    st_static = stats_fill(sim['t_fill_static'], wet)
    st_casc = stats_fill(sim['t_fill'], wet)
    V_gap = float(sum(mine.gap_volume(e) for e in range(len(mine.u)) if wet[e]))
    gap_Q_days = V_gap / Q_IN / 86400.0
    sum_q0 = float(sim['q0'][wet].sum())

    n_wet_nodes = int(np.isfinite(t_node).sum())
    n_wet_edges = int(wet.sum())
    n_filled = int(np.isfinite(sim['t_fill'][wet]).sum())
    n_inf_after = int((wet & ~np.isfinite(sim['t_fill'])).sum())

    exp_lo, exp_hi = (2.64, 98.64) if mk == 1 else (2.98, 150.37)
    t_node_ok = abs(tn.min() / 60.0 - exp_lo) < 0.02 and abs(tn.max() / 60.0 - exp_hi) < 0.02

    print(f'==== mine{mk} ====')
    print(f'  n_wet nodes={n_wet_nodes} edges={n_wet_edges}')
    print(f'  t_node min/max min: {tn.min()/60:.2f} / {tn.max()/60:.2f} (expect {exp_lo}-{exp_hi})')
    print(f'  sum_q0={sum_q0:.6f}')
    print(f'  t_fill_static min/med/max min: '
          f'{st_static["min_min"]:.2f} / {st_static["med_min"]:.2f} / {st_static["max_min"]:.2f}')
    print(f'  t_fill_cascade min/med/max min: '
          f'{st_casc["min_min"]:.2f} / {st_casc["med_min"]:.2f} / {st_casc["max_min"]:.2f}')
    print(f'  t_fill_cascade max days: {st_casc["max_days"]:.2f}')
    print(f'  gap/Q days (LB): {gap_Q_days:.2f}')
    print(f'  conservation: filled={n_filled} vs wet={n_wet_edges}, INF left={n_inf_after}')

    if n_inf_after:
        inf_idx = np.where(wet & ~np.isfinite(sim['t_fill']))[0]
        print(f'  INF edge sample (up to 20):')
        for e in inf_idx[:20]:
            print(f'    {mine.eid[e]} share={sim["share"][e]:.4g} q0={sim["q0"][e]:.4g} '
                  f't_enter_min={sim["t_enter"][e]/60:.2f}')

    # sane: no INF; max not explode vs static; max not meaningfully below gap/Q;
    # mine1 max drops from ~87d toward ~34d (allow up to ~45d)
    sane = (
        n_inf_after == 0
        and t_node_ok
        and st_casc['max_days'] <= st_static['max_days'] + 1e-9
        and st_casc['max_days'] + 0.05 >= gap_Q_days  # not below LB
        and (mk != 1 or (30.0 < st_casc['max_days'] < 45.0))
        and (mk != 2 or st_casc['max_days'] < st_static['max_days'] + 0.5)
        and abs(sum_q0 - 1.0) < 0.05
    )
    out = {
        'n_wet_nodes': n_wet_nodes,
        'n_wet_edges': n_wet_edges,
        't_node_min_min': float(tn.min() / 60.0),
        't_node_max_min': float(tn.max() / 60.0),
        't_node_unchanged_vs_expected': bool(t_node_ok),
        'sum_q0': sum_q0,
        't_fill_static': st_static,
        't_fill_cascade': st_casc,
        'V_gap_wet_m3': V_gap,
        'gap_over_Q_days': gap_Q_days,
        'n_filled_cascade': n_filled,
        'n_inf_cascade': n_inf_after,
        'sane': bool(sane),
    }
    return mine, sim, out


def main():
    report = {}
    sims = {}
    mines = {}
    for mk, A in ((1, A1), (2, A2)):
        mine, sim, out = run_one(mk, A)
        mines[mk] = mine
        sims[mk] = sim
        report[f'mine{mk}'] = out

    report['mine2_overflow_sill'] = mine2_sill(mines[2], sims[2])
    print('==== mine2 sill ====')
    print(json.dumps(report['mine2_overflow_sill'], indent=2, ensure_ascii=False))

    sane = all(report[f'mine{mk}']['sane'] for mk in (1, 2))
    print('SANE?', sane)
    for mk in (1, 2):
        r = report[f'mine{mk}']
        print(f"  mine{mk} sane={r['sane']} max_casc_d={r['t_fill_cascade']['max_days']:.2f} "
              f"gapQ={r['gap_over_Q_days']:.2f} inf={r['n_inf_cascade']} sum_q0={r['sum_q0']:.4f}")

    os.makedirs(OUT, exist_ok=True)
    path_json = f'{OUT}/q1_cascade_cmp.json'
    with open(path_json, 'w') as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print('wrote', path_json)

    if sane:
        for mk in (1, 2):
            p = f'{OUT}/result1-{mk}-cascade.xlsx'
            export_flood(sims[mk], mines[mk], p)
            print('wrote', p)
    else:
        print('NOT sane — skip writing cascade xlsx (result1-*.xlsx untouched)')

    return report


if __name__ == '__main__':
    main()
