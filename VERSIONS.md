# Test build history

One entry per test build. The version is shown in the bottom right corner of the main menu.
Each IPA is named by version and commit, and the build stops if its files differ from that commit.

## v0.6.0 (2026-12-31)

- **Branch:** `release/0.6.0`. Built from `7fcd728`, Actions run 52843944664.
- **Base:** v0.5.0 (`644174e`)

| Pull request | Commit | Change |
|---|---|---|
| #20 | `42e79cd` | Fighters return behind their base, marked healing ground, towers take more damage by level and match time |
| #23 | `f83e227` | Fighters could freeze in battle on 64-bit devices |
| #24 | `d05c1ab` | The whole battle screen in the scroll style |
| #25 | `2c74174` | Gold frame and larger chakra bar on the two special skill buttons |
| #26 | `fda8de5` | A picture of its own for every skill |

**Tested by Arbi:** yes, on iPhone, in a 3v3 match. Problem found: a team that gets ahead can't be stopped any more (#20's tower damage by level and time is the likely cause, not confirmed). Nothing else was wrong, including the battle screen and frozen fighters.

## v0.5.0 (2026-12-30)

- **Branch:** `release/0.5.0`. Built from `644174e`, Actions run 52787423343.
- **Status:** replaced by v0.6.0.
- **Base:** v0.4.0 (`aa0c8cf`)

| Pull request | Commit | Change |
|---|---|---|
| #12 | `1060f5c` | Half-drawn select screen on repeat visits; low-memory warnings no longer break menus |
| #20 | `3bff72e` | Active effects with seconds left, skill timing fixes, easier Guardian (50,000 health instead of 120,000, beast form heals to 70%) |
| #21 | `a09fee3` | Japanese scroll look for the battle panels |
| #22 | `3466716` | Ramen button shows its countdown and price |
| #23 | `8355397` | The upgrade button answers every press |

The release branch also uses `CCSize` instead of `Size` in the upgrade button (#23), because `Size` does not exist in iPhone builds.

**Tested by Arbi:** no result reported.

## v0.4.0 (2026-12-30)

- **Branch:** `release/0.4.0`. Built from `aa0c8cf`, Actions run 52766200207.
- **Status:** replaced by v0.5.0.
- **Base:** v0.3.1 (`5d67e51`)

| Pull request | Commit | Change |
|---|---|---|
| #12 | `e4d4a07` | Pick your teammates in every team mode |
| #15 | `c37e660` | Upgrades bought with battle coins |
| #17 | `980e509` | Controls clear of the camera, tower bar, scoreboard with assists |
| #18 | `4861c41` | Sharper skill pictures |

**Tested by Arbi:** yes, on iPhone. Problems found: the select screen came up half drawn after a match of about 15 minutes (fixed in v0.5.0, #12), the Guardian was too hard and caused stalemates (v0.5.0, #20), the upgrade button did nothing when pressed and its price was unclear (v0.5.0, #23). The other checklist items were not reported one by one.

## v0.3.1 (2026-12-30)

- **Branch:** `release/0.3.1`. Built from `5d67e51`, Actions run 52720429912. Merged into `ios-port` by #19.
- **Base:** v0.3.0 (`c001ce6`)

| Pull request | Commit | Change |
|---|---|---|
| #16 | `40031ee` | Crash when leaving a match while a puppet or mask is alive; the previous run's log is kept |

**Tested by Arbi:** yes, on iPhone, as a general pass ("fine"). The checklist items were not reported one by one.

## v0.3.0 (2026-12-30)

- **Branch:** `release/0.3.0`. Built from `c001ce6`, Actions run 52695249937.
- **Status:** replaced by v0.3.1.
- **Base:** v0.2.0 (`8f0e9e7`), merged into `ios-port` by #13

| Pull request | Commit | Change |
|---|---|---|
| #8 | `c1e349a` | Credits page as text, ready for contributors |
| #11 | `c2b7988` | Bot difficulty (Easy, Normal, Hard) and shared attack cancel rules |
| #12 | `3447477` | New character select screen |
| #14 | `0e8a3c2` | The game's own icon on the home screen |

**Tested by Arbi:** yes, on iPhone. The game crashed after quitting a match early, when going back to the main menu. The Credits page works.

**Known issue:** leaving a match while one of Kankuro's or Chiyo's puppets, or one of Kakuzu's masks, is alive crashes the game. It was in v0.1.0 and v0.2.0 too. Fixed in v0.3.1 (#16).

## v0.2.0 (2026-12-30)

- **Branch:** `release/0.2.0`. Built from `8f0e9e7`, Actions run 52690449934.
- **Base:** v0.1.0 (`a2a64e0`)

| Pull request | Commit | Change |
|---|---|---|
| #2 | `544a7e7` | Idle and running animations: Naruto, Kiba, Shino, Ino |
| #3 | `95974dd` | Pixel-art impact effect for normal attacks |
| #4 | `1497687` | English interface |
| #5 | `b423ee6` | Crisp towers, frogs and backgrounds |
| #6 | `0db69f1` | Idle and running animations: 14 more fighters |
| #7 | `8c860f2` | Crash on return to the menu after a guardian appeared |
| #9 | `0f7eb9b` | IPAs only from release branches or by hand |
| #10 | `0024777` | Random crashes in battle and on return to the menu |

**Not included:** #8 (credits list) and #11 (bot difficulty and attack canceling).

**Tested by Arbi:** yes, on iPhone, as a general pass ("working great"). The checklist items were not reported one by one.

## v0.1.0 (2026-12-30)

- **Commit:** built from `49cade6`, merged as `a2a64e0` with identical files. Actions run 52661661568.
- **Included:** #1 (Sai's skill sheet, saves for newer fighters, asset check).
- **Shown in the game as:** v 2.10
- **Tested by Arbi:** yes, on iPhone. No problems in the first test.
- **Reported later:** the main menu broke after winning a match (fixed in v0.2.0, #7 and #10), towers, frogs and backgrounds looked soft (#5), mixed languages (#4), bots too hard (v0.3.0, #11).
