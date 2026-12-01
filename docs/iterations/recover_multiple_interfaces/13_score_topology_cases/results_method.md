# Freeze the method outputs for the topology diagnostic

On 1 December 2026, W7 ran the frozen activity 12 direct package once on each of W6’s eight anonymous observations. Four manufactured scenes each provided one clean TX0 observation and one with stored 5% noise. Every case used the same code, weights and settings. W6 uses the frozen activity 12 outputs for the separate 24-scene breakdown. [Locked package command](../11_prepare_final_replay_controls/run_final_comparison.md)

W6 supplied manufactured dataset identifiers. Their `release_sha256` field records the manufactured source artifact, `3e4182ea03bae9232b4c0926d9a4f493df972492d829d61b22675420adb22e94`. W7 independently checked the SHA-256 of each input NPZ against W6’s [diagnostic release](../../../../results/multiple_interfaces/2026-12-01_score_topology_cases/release_manifest.json). Each inference received only that neutral file, its digest and the pinned April assets. W6 kept the scene assignments and truth for scoring.

The package retained the finalist, standalone bounded_raw, native April and clipped April. It returned 32 of 32 endpoint maps. Failed packages numbered 0. W7 checked every returned prediction file, map and result digest. The [method freeze and work receipts](../../../../results/multiple_interfaces/2026-12-01_score_topology_cases/method_receipts.json) bind all retained files to the eight input hashes and record any failures.

Method freeze SHA-256 is `1917dd1c48b48d2fa557807bec5713157fae1ece7cacab997d1fb25d191c55cc`. The freeze precedes W6’s comparison with scene truth. [Activity plan](plan.md)
