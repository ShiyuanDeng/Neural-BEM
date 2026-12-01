# Fresh development inputs

On 1 December 2026 the custodian published the draw in `94033088012cf0c1a788ed14c181a77485795d48` before opening fresh data. The 160 original exclusions and eight additional historical exclusions left 1,032 eligible indices. The first 24 by the original hash order were exported. All 72 files passed their SHA-256 checks. [Exclusion evidence and plan](plan_fresh_inputs.md) · [Ordered IDs and rank hashes](../../../../results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits/inputs/draw.json)

**Indices in draw order**

729, 456, 431, 900, 556, 479, 1011, 696, 894, 558, 432, 330, 762, 1061, 629, 1021, 609, 910, 304, 485, 480, 172, 817, 548.

| Manifest | Files | SHA-256 of manifest |
|---|---:|---|
| [Ordered draw](../../../../results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits/inputs/draw.json) | 24 IDs | `07150f72de144765f29ce383154b492aed1d55312b0f8903de0ab50738e4c14d` |
| [Clean observations](../../../../results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits/inputs/fresh_development_manifest.json) | 24 | `27959552e519eb36cc468a5895bdf59429ba9686962d5db68e7745b226e03eb6` |
| [Stored 5% observations](../../../../results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits/inputs/fresh_development_noise05_manifest.json) | 24 | `dc4feca3aebbca7f4e918fb18cd38d512733cf59d1681c8734245f9aff016a0f` |
| [Scorer-only truth manifest](../../../../results/multiple_interfaces/2026-12-01_correct_learned_images_with_boundary_fits/inputs/truth_scoring_only/fresh_development_manifest.json) | 24 | `c42e001381eee5c2d0feb9aa18a209d72f752f62f291e83f6ec9b49773f7613c` |

Each manifest carries the draw commit, draw SHA-256, ordered case IDs and `cases[case_id].sha256`. Files are named `<case_id>.npz`. Each manifest sits beside its data directory and uses that directory's name followed by `_manifest.json`.

The exporter reused the activity 06 observation and noise code. It read three shared coordinate arrays and just the 24 locked rows from each of the real field, imaginary field and permittivity arrays. The retained release had already passed the activity 06 full-file SHA-256 check. This export checked its provenance, file identity, size, change time and serialized layout, then used exact byte-range reads for the selected rows. [Exporter](../../../../experiments/reconstruct_single_view/fresh_development_inputs.py)

Checks confirmed the original observation schema on all 48 files. Each clean observation matches the selected scene's TX0 column exactly. Each noisy observation matches the activity 06 noise routine byte-for-byte at the original index. The 24 separate scorer files carry `case_id`, `release_sha256`, `relative_permittivity` (64 × 64), `scattered_all_transmitters` (32 × 16) and `sources_m` (16 × 2). The export had zero failures. Scoring awaits the investigator's prediction freeze.
