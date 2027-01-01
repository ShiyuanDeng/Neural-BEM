# The page shows all 13 failed cases: tuned fixed is fastest, frequency only fails least

1 January 2027, by visualiser (Claude Opus 5.6) · [Plan](plan.md) ·
[Activity 30, the runs shown](../../test_joint_inversion/30_recheck_early_choices/results.md) · [Offline page](page/index.html) · [Code](code/)

**Of 320 cases, tuned fixed failed 9, repaired joint 7 and frequency only 6.** Together that is 13 cases, and 10 of them are concave stars.
Three cases failed with all methods. I ran no fit: everything comes from the saved run `2027-01-01_early_new`.

![Runtime against shape loss of all 320 cases for each method](figures/runtime_and_failures.png)

## Where it is

| Page | Address | Version |
|---|---|---|
| Where three methods fail | https://claude.ai/artifact/Ls9QsjcCdyBxqs3cnfddDs | `1798810798-c621` |

- **Private:** only the user can open the link. It is a new page, created once.
- **Same file online and offline:** the server lists the hosted file with the size and hash of [`page/index.html`](page/index.html), 2,773,658 bytes,
  SHA-256 `9ff97cd3a5261efc7223cfca68d489b5859ef8dc6577ae1069a2d52e74408a89`. It needs no network.
- **Older pages kept their versions:** activity 01 here `1798780040-02ca`, 56 `1798713947-48e8`, 26 `1798635371-ca19`, 30 `1798636048-8fa9`,
  31 `1798636052-d72e`.

## Runtime and failures

| | Tuned fixed | Repaired joint | Frequency only |
|---|---:|---:|---:|
| Failed of 320 | 9 | 7 | 6 |
| Mean runtime | 0.373 s | 0.403 s | 0.385 s |
| Mean runtime, failed runs | 0.413 s | 0.556 s | 0.392 s |
| Mean time spent choosing | 0 | 0.038 s | 0.012 s |
| Mean shape loss | 5.20% | 5.30% | 4.70% |
| Stopped by the time limit | 0 | 5 | 2 |

| Shape loss of the 13 cases, failures in bold | Tuned fixed | Repaired joint | Frequency only |
|---|---:|---:|---:|
| Concave star 1, draw 0 | **25.7%** | 23.5% | **25.7%** |
| Concave star 1, draw 1 | **33.0%** | **33.4%** | **33.0%** |
| Concave star 65, draw 0 | 3.6% | **30.2%** | 3.7% |
| Concave star 89, draw 0 | **37.1%** | 1.7% | 3.2% |
| Concave star 89, draw 1 | **37.2%** | 9.6% | 3.0% |
| Concave star 93, draw 1 | **35.9%** | **35.6%** | **35.9%** |
| Concave star 97, draw 0 | 19.7% | **36.1%** | 19.7% |
| Concave star 137, draw 0 | **34.4%** | 14.4% | **34.4%** |
| Concave star 137, draw 1 | **34.6%** | 24.0% | **34.6%** |
| Concave star 149, draw 1 | 2.2% | **29.2%** | 3.3% |
| Fine lobes 87, draw 1 | **72.3%** | **73.3%** | **42.2%** |
| Narrow notch 106, draw 1 | **61.9%** | 1.8% | 3.9% |
| Narrow notch 110, draw 1 | 1.2% | **61.2%** | 0.8% |

![All 13 cases with the outlines of each method and where each went wrong](figures/all_13_failed_cases.png)

## Why they fail

These are symptoms in the saved runs, not proof of a cause. They count the 22 failed runs of the three methods.

- **A poor first fit:** 20 were at 25% shape loss or worse after the first fit at 0.4 GHz. But 200 of the 938 passed runs began as badly.
- **The third frequency:** shape loss rose in that fit in 20 of the 22. Six returned an earlier fit because later outlines cross themselves.
- **Not the time limit:** no failed run hit it. The slowest failure took 0.878 s. The 7 runs that did hit it all passed.
- **The loss warns of most:** 20 returned a fit with loss above 20, where noise gives about 1. So did 32 passed runs. Star 1 draw 1 and star 65
  draw 0 of the joint method returned 1.13 and 3.37, so there the readings gave little warning.
- **Material:** 6 of the 22 were also more than 20% off in permittivity. None failed on material alone.

## The player

![Narrow notch 106 in full screen](figures/player_notch_106.png)

All 320 cases can be played with three methods or any two, and filtered by which method failed. It has steps, playback, full screen, and a table
with fitting and choosing apart.

- **Times are saved clock times.** Accepted steps inside a fit have no saved time on the run's clock, so the page gives only their number.
- **Scores are the saved ones.** The joint method scored two places for link 5, the fixed one and a moved one, and always took the moved one.
  Other places are marked “not scored” and read links “not available”. The other two methods show “no score”.
- **Loss after the warm-up** is the value that the first fit saved when it began.

## Checks

None failed on this exact file, all on 1 January.

- **Build:** file hashes, and every saved shape loss, clock and total, agree with the run and with activity 30.
- **Against the raw records:** 269,062 comparisons of what Chrome showed, for all 320 cases and three methods, by code that shares nothing
  with the build.
- **In Chrome without network:** 734 tests of stepping both ways, filters, all 39 small outlines, playback at real speed, full screen, and layout from
  360 to 1920 px, with dark at 1280 px.
- **Found and fixed:** the loss chart labelled the last fit even when an earlier one was returned. It now marks the returned fit.

![The player on a phone](figures/on_a_phone.png)

## Limits

- Simulated data. The differences in failures and in mean shape loss are not established: the intervals in activity 30 include zero.
- Runtime excludes taking the readings. Tuned fixed needs 5 requests and the other two need 10. Runs shared the computer with 15 others.
- The page stores rounded values, so the last printed digit of a time or a score can differ by one from the record.
- **Not checked:** the hosted page in a browser, and browsers other than Chrome.
