# American Renewal: USA Rework (HOI4 1.20.1, base game + DLC)

A historical rework of the United States. It needs no DLC, and uses the DLC you own (designers, intelligence agency, MIOs, special projects); see *DLC compatibility*. Every ID in the mod starts with `USAR_`.

**Do not run it with Millennium Dawn or other mods that replace the USA, its focus tree or the technology files.**

## Install
1. Launch HOI4 once, so that `~/Documents/Paradox Interactive/Hearts of Iron IV/mod/` exists.
2. Copy `usa_rework/` and `usa_rework.mod` into that folder.
3. Enable the mod in the launcher.

## Systems

### Three meters (0–100), shown in the American Politics decisions
| Meter | Starts at | What it does |
|---|---|---|
| Great Depression | 100 (1939: 70) | A dynamic spirit that scales with the meter: up to −25% stability, −0.25 PP per day, +40% consumer goods, −20% construction speed, −30% conscription, −15% resources. Until war production starts (at war, War Mobilization 30+, or 1940) it cannot fall below 20, and The Depression Ends also needs war or War Mobilization 30+. It is removed at 0. |
| Interventionist sentiment | 10 | Moves war support between −15% and +15%. It gates Cash and Carry (25), Destroyers for Bases (35), the Arsenal of Democracy (40) and Lend-Lease (50). |
| Congressional support | 60 | Moves PP gain between −20% and +20%. It gates legislation: Lend-Lease, the Selective Service Act and the FLSA all need 50+, and Court packing needs 70+ to pass. |

Always change a meter through `USAR_<meter>_<up|down>_<n> = yes`. These calls come from `tools/gen_meters.py`.

### Congress: one system (`tools/gen_congress.py`)
The Congress meter and vanilla's House/Senate panel (Man the Guns) are the same thing, and vanilla's Congress decision category is its home: the category text shows the meter and the seats, and it holds the mod's Congress decisions.
- **Meter to seats:** when the meter moves, both chambers move by the same share of seats.
- **Seats to meter:** when the seats move, the meter becomes the average share of both chambers. Seats move through vanilla's elections, vanilla events and the state-investment missions.
- **Game start:** the starting seats come from the starting meter.
- **Decisions:** vanilla's lobbying, budget, research-grant and statehood decisions are gone. The category has Whip the Votes, Federal Patronage, Pork-Barrel Projects, Bargain with the Southern Democrats, A Bipartisan Cabinet (from September 1939), Defense Appropriations (needs 50+), The Truman Committee (from March 1941) and Campaign for the Midterms (summer and autumn of 1938, 1942, 1946 and 1950). Vanilla's event-driven "invest in a senator's state" missions and the Civil War readmission stay. The new decisions are in `common/decisions/usar_congress.txt`; `MTG_congress.txt` is vanilla's file cut down to the kept ones.
- **Statehood** for Alaska and Hawaii is one postwar focus (`USAR_statehood`, under The Baby Boom): cores, two senators each and the 49- and 50-star flags; Puerto Rico becomes a Commonwealth.
- **How it is wired:** every vanilla seat change ends in `USA_recalc_congress_icon_frames`. `gen_congress.py` writes a copy of vanilla's `USA_scripted_effects.txt` in which that effect also calls `USAR_congress_from_seats`. After a game update, rerun the script.

### Focus pacing
A focus costs `cost × 7` days. Standard focuses are `@short = 5` (35 days). Milestones and big programs are `@long = 10` (70 days).

### Focus tree (228 focuses)
- **Politics:** Court packing vs. waiting for retirements, the 1938 purge vs. a deal with the conservative coalition, the third term, EO 8802, the Four Freedoms.
- **Second New Deal:** WPA, CCC, TVA (Tennessee/Alabama), Grand Coulee (Washington/Oregon), the FLSA, then pump priming vs. a balanced budget. A balanced budget brings on the 1937 recession.
- **Arsenal of Democracy:** Detroit retooling (Michigan), the Kaiser shipyards (California/Oregon), the aircraft belt (California), synthetic rubber (Ohio), Liberty ships, the War Production Board.
- **Foreign Policy:** the Good Neighbor policy, the Quarantine speech, Cash and Carry, Destroyers for Bases, Lend-Lease, the Atlantic Charter, the Japan embargo ladder (moral embargo → scrap metal → oil → Hull Note), Europe First vs. Pacific First.
- **Army / Navy / Air / Science / Intelligence:** Marshall, the Louisiana Maneuvers, the Two-Ocean Navy Act, the Essex/Gato/Iowa classes, the Norden bombsight, the NDRC → Manhattan Project, Station HYPO, MAGIC, the OSS, BRUSA, the Jedburghs.

- **Military** (`tools/gen_military.py`): Army, High Command, Armor, Air and Navy columns, with historical generals and admirals (Eisenhower, Patton, Bradley, MacArthur, Nimitz, King, Halsey, Spruance, LeMay), whose focuses and decisions depend on who is in command.
- **Industry:** a full Arsenal of Democracy branch (retooling, shipyards, the aircraft belt, synthetic rubber, Big Inch, the War Production Board).
- **Postwar** (`tools/gen_postwar.py`): the UN, Bretton Woods, the Marshall Plan, NATO and the Korean War. The branch is always visible, but its root needs WW2 to be won (Germany and Japan defeated, or peace after 1947).

### Layout, sections and shortcuts (`tools/focus_layout.py`)
- The tree has six framed sections, each with a title banner, in three rows:
  - Industry and Economy: the New Deal, industry, science and the bomb (the continuous focuses sit to its left);
  - US Army (army, high command, armor) | US Navy | USAF;
  - Intelligence | War and Politics (politics, foreign policy, after the war).
- Six shortcut buttons, one per section, center the view on the section's top row.
- The frames are focus inlay windows (`common/focus_inlay_windows/usar_sections.txt`, `interface/usar_sections.gui/.gfx`). Their backgrounds are `alwaystransparent`, so clicks pass through to the focuses.
- Every focus is still designed in one long row of columns. `focus_layout.place()` maps those coordinates onto the sections; the generators call it.
- The layout in force is recorded on the `# Layout:` line of the focus file. Change `SECTIONS`/`ROWS`/`DEPTH` and rerun `focus_layout.py`: it moves every focus from the recorded layout to the new one. Then rerun the generators and `make_art`.
- `FRAME_PAD` and `ORIGIN_PX` set where the frames sit in pixels. They were measured in game (1.20): a focus at grid (x, y) has its icon centre at (x*96 + 134, y*130 + 69) on the inlay canvas.
- `tools/make_art.py` tints icons by branch, using `branch_at()`.

### The atomic bomb and the surrender of Japan (`tools/gen_atomic.py`)
- Below the Manhattan Project: Oak Ridge, Los Alamos, Hanford → Little Boy, Fat Man → Trinity (event), Silverplate (needs the B-29), Project Alberta (needs the Marianas) and the Interim Committee → The Decision.
- **The Manhattan Project panel** (`tools/gen_atomic_ui.py`): a decision category that appears once the Manhattan Project focus is started. It holds the Hiroshima, Nagasaki and surrender decisions and a scripted GUI panel in the game's own style (composited from the vanilla decision-view textures, with real photographs of the project toned like the vanilla decision pictures): the current phase, Oak Ridge / Los Alamos / Hanford with progress bars and days left, Little Boy and Fat Man (not started / awaiting material / ready / used), and 14 milestone markers with tooltips. A daily tick (`on_daily_USA` → `USAR_atomic_tick`) keeps the numbers.
- **No early bomb:** the Uranium Committee needs the Einstein letter (October 1939 at the earliest) and the Manhattan Project needs a war. Fissile material takes time: Little Boy can only start once Oak Ridge has run 540 days, Fat Man once Hanford has run 365 days (`U235_DAYS`, `PU_DAYS` in `gen_atomic.py`). Using a bomb also needs Germany defeated (the Potsdam Declaration) and the Marianas.
- The Decision unlocks two Pacific War decisions: **Hiroshima** (needs the Potsdam Declaration and Hiroshima in Japanese hands) and **Nagasaki** (at least two days later). Each drops a bomb on the city (`launch_nuke`, no stockpiled bomb needed) and fires a world news event.
- **Japan surrenders** once the Marianas (646), Iwo Jima (645) and Okinawa (526) are in Allied hands and both bombs have fallen: Japan gets *The Sacred Decision* (usar.804). The AI always accepts; a human Japan may fight on (with a heavy penalty, see the Pacific War), and the USA can then *Demand Japan's Surrender* every 30 days. Surrender is a peace conference: Japan and its subjects lose, and every country at war with it wins. The USA gets *Tokyo Bay* 18 days later, and the flag `USAR_japan_surrendered` counts as Japan defeated for the postwar branch.

### Doctrines, laws, advisors, high command
- US-specific subdoctrines (land, air, sea), laws (Selective Service, the war economy, Cash and Carry trade), advisors with historical traits, and High Command decisions (unleash Patton, the Ghost Army, coalition management, MacArthur's communiqués, relieve and replace).

### Research: a U.S.-only tech tree (`tools/gen_tech.py`)
- Industry, electronics, infantry/support/artillery, armor and air are reworked **for the USA only**. Every other country keeps vanilla research.
- Each vanilla tech in those trees gets `allow_branch = { NOT = { original_tag = USA } }` and a twin `USAR_<id>` with historical names (M1 Garand, M4 Sherman, P-51, B-29, ENIAC, Big Inch, Buna-S) that only the USA can see.
- 17 tedious incremental pairs are merged into one tech (cost ×0.85 of the pair).
- The USA's starting techs (`history/countries/USA - USA.txt`) are swapped for twins.
- The DLC trees are twinned too: `NSB_armor` (No Step Back) and `bba_air_techs` (By Blood Alone). The game picks the tree by DLC, so the USA always gets the U.S. version of whichever tree is active.
- Sub-technologies (tank destroyer/SPAA/artillery variants, carrier planes) get twins as well, because a sub-technology may have only one parent.
- The mod overrides those 9 vanilla technology files and the USA history file. Tech files must be written **without** a UTF-8 BOM, or the game drops them (the validator checks this).

### U.S. infantry and support techs to 1950 (`tools/gen_tech_1950.py`)
- After the U.S. twins: Recoilless Rifles (1946, new equipment *M1 Garand and M18 Recoilless Rifle*) → The Infantry Conference (1947) → The 3.5-inch Super Bazooka (1950, new equipment *M1 Garand and M20 Super Bazooka*); Heavy Recoilless Rifles and Mortars (1948).
- One more support-company level each: Postwar Combat Engineers, Occupation Constabulary, Ordnance Rebuild Programs (1947); Helicopter Reconnaissance, AN/GRC Radio Sets (1948); MASH and Helicopter Medevac, the M35 Deuce-and-a-Half (1950). Helicopter companies are vanilla Götterdämmerung subunits; without them those lines do nothing.
- *A Police Action* (Korean War) gives research bonuses for the Super Bazooka and MASH.
- Icons reuse vanilla art. Rerun after `gen_tech.py`, which rewrites the tech files.
- `tools/gen_tech_years.py` copies vanilla `interface/countrytechtreeview.gui` and adds year labels 1947–1950 to the Infantry and Support tabs, widening their scroll areas to reach the 1950 column. Rerun it after a game patch that changes the tech screen.

### Decisions
- **Lend-Lease** (`tools/gen_lendlease.py`):
  - Targeted shipments (small arms, support equipment, artillery, AT guns, trucks) to any country fighting the Axis.
  - Supply routes to the USSR: the Arctic convoys carry a 25% chance of losing half the cargo (PQ 17). The Persian Corridor makes every shipment 50% larger with no losses. ALSIB adds an air ferry route.
  - Reverse Lend-Lease, plus shipment milestones.
- **Intelligence:** MAGIC, ULTRA, Operation Vengeance (Yamamoto), the Duquesne ring, the Jedburghs, Halyard, Sunrise, Alsos, Paperclip.
- **European Theater:**
  - The sequence is Bolero → Torch → Husky → Overlord → Cobra, Dragoon and Market Garden.
  - Overlord gets stronger with each preparation you finish: Mulberry, Neptune, Fortitude, the Jedburghs, transport bombing ≥ 40, and Luftwaffe defense < 30 (air supremacy).
  - A weather event, built on Stagg's forecast, decides whether the landing comes as a surprise, runs into a storm, or is postponed.
- **Pacific War:**
  - Doolittle raid, Midway (an ambush if HYPO is done), and the submarine war.
  - Two drives: Watchtower → Cartwheel → King II, and Galvanic → Flintlock → Forager → Detachment → Iceberg → Downfall.
  - Each operation needs the previous island held by you or your allies.
  - The Potsdam Declaration.
  - **The Pacific Fleet after Pearl Harbor** (`common/ideas/usar_ideas_pacific.txt`): a human USA attacked at Pearl Harbor gets *The Pacific Fleet Crippled* with no time limit (−30% repair speed, −25% naval AA, −15% naval intel, −10% navy org; against Japan −30% spotting, −35% capital ship attack, −30% screen attack). It is rebuilt in three steps, each a decision with a timer: *Salvage Pearl Harbor* (30+ dockyards, 120 days) → *Damaged*; *Rebuild the Pacific Fleet* (Midway fought, Essex class focus, 45+ dockyards, 150 days) → *Recovering*; *The Fast Carrier Forces* (Fast Carrier Task Force focus, Watchtower launched, 90 days) → gone. An AI USA keeps vanilla's 180-day Day of Infamy. All three stages end with the war with Japan.
  - **Fix the Mark 14 Torpedo** can only be started after nine months of war with Japan, or from June 1943.
  - **The road to Tokyo:** the Pacific War category shows a checklist for Japan's surrender (the Marianas, Iwo Jima, Okinawa, Hiroshima, Nagasaki) and the state of the fleet. The mission *The Road to Tokyo* starts with the war: if Japan has not surrendered or been beaten within five years, *War Weariness* (−15% stability, −20% war support, +5% consumer goods) lasts until the war with Japan ends (usar.168).
  - **An AI Japan holds its home islands** (`common/ai_strategy/usar_japan_home_islands.txt`): at war with the USA it keeps 20% of its army as garrisons on the home islands. Once an enemy holds the Marianas, Iwo Jima or Okinawa, it gets *Ketsu-Go* (+30% core defense, +5 max dig-in, +25% coastal forts, +30% recruitable population), garrisons another 20% and prioritizes Japan (weekly `USAR_ketsu_go_check`; the USA gets usar.166). No units are spawned, and a human Japan never gets it.
  - **A human Japan that refuses to surrender** gets *The Glorious Death of One Hundred Million* (−30% army morale, −20% army org, −20% factory output, −0.5% stability a week) until the war with the USA ends; each later refusal costs another 10% stability and war support.
- **Army Readiness** (`common/ideas/usar_ideas_army_readiness.txt`, `common/decisions/usar_army_readiness.txt`): a human USA starts with *The Hollow Army* (−20% division org, −15% attack, −10% defense, +30% training time), added on day 1 by usar.169. It is removed in three steps, each a decision with a timer in the Army Readiness category:
  - *Expand the Regular Army*: the Marshall focus and 30+ divisions, 50 PP, 120 days → *A Green Army* (−10% org, −10% attack, −5% defense, +15% training time).
  - *The Carolina Maneuvers*: the Louisiana Maneuvers focus, 60+ divisions, 25 command power and 35 army experience, 90 days → *Untested in Battle* (−10% attack, −10% morale).
  - *Lessons of Kasserine*: the Army Ground Forces focus, at war, 25,000+ casualties, 50 PP, 60 days → removed, +25 army experience.
  - An AI USA never has it (`cancel = { is_ai = yes }`).
- **Strategic Air Campaigns:** the full bombing model in `common/scripted_effects/usar_bombing_effects.txt`.
  - **Your bombers:** you build up bomber strength in each theater.
  - **Enemy fighters:** they regenerate every month. Regeneration is cut by damage to aircraft plants and to oil.
  - **Escorts:** none, then P-47s (30% coverage), then P-51s with drop tanks (75%). "Release the fighters" trades more bomber losses for double the Luftwaffe kills.
  - **Target systems:** Germany has 5 (oil, aircraft, bearings, transport, U-boat pens) and Japan has 3 (engines, urban industry, shipping). Each has its own repair rate.
  - **Raids:** each one rolls for weather, then works out damage, bomber losses and fighter attrition, and ends with a mission report. Crews stand down for 14 days between raids.
  - **Effects:** damage turns into live penalties on GER/JAP (fuel, factory output, efficiency, dockyards, stability).
  - **Historical operations:** Tidal Wave, Schweinfurt–Regensburg, Big Week, the Transportation Plan, the Oil Plan, Clarion, Matterhorn → the Marianas → Iwo Jima escorts, LeMay's choice, Starvation.
- **Home Front:**
  - EO 9066, Japanese American incarceration and how it ended (Endo/Korematsu).
  - Enemy-alien internment: hearing boards, Columbus Day 1942, deportations from Latin America.
  - The 442nd and the MIS linguists, POW labor under the Geneva Convention.
  - These follow the historical record and its costs: incarceration is a political decision with penalties, not an economic bonus.

- **The Nuremberg Trials:** Jackson, the London Charter, archives, filming the camps, Ashcan, then the IMT and the subsequent trials. Evidence and tribunal legitimacy decide whether the verdicts set the Nuremberg Principles or are remembered as victor's justice.
- **The Korean War:** partition at the 38th parallel, the northern invasion, Pusan, Inchon, crossing the 38th, Chinese intervention, MacArthur's relief and Panmunjom.

### Events
There are 93 events. Most fire on the historical date or trigger.

### DLC compatibility
Every DLC effect sits inside `if = { limit = { has_dlc = "..." } }`, so the base game is unaffected.
- **Designers (No Step Back, By Blood Alone, Man the Guns; `tools/gen_designs.py`):** 25 historical designs: M3 Stuart through M26 Pershing, B-17F through P-80, Fletcher through Iowa. Each one is unlocked by its focus. It is created as soon as the USA has every chassis and module tech it needs, and checked again when research finishes. Designs are checked against the game's own equipment and module definitions (`tools/equipcheck.py`; its self-test passes on all 692 vanilla designs).
- **Arms Against Tyranny:** the U.S. MIOs work. Their vanilla focus requirements map to this tree:
  - Detroit Arsenal → *M3 Lee*;
  - Tank Destroyer Board → *Seek, Strike, Destroy*;
  - Baldwin → *National Security Act*.
- **La Résistance (`tools/gen_dlc_extras.py`):**
  - *Coordinator of Information* founds the agency.
  - *OSS* adds the OSS spirit, commando training and the Savoldi and Obolensky operatives.
  - *MAGIC* and *BRUSA* add the decryption and cipher upgrades.
  - *Jedburghs* and *Operation Halyard* add the Joyeuse and Musulin operatives.
- **Götterdämmerung:** breakthrough progress comes from:
  - the *Uranium Committee* and *Manhattan Project* (nuclear);
  - the *Radiation Laboratory* and *Jet Program* (air);
  - the *Proximity Fuze* (naval).
- **Vanilla systems that check techs (`tools/gen_compat.py`):** 26 vanilla files are overridden with each `has_tech = X` turned into `OR = { has_tech = X has_tech = USAR_X }`. This is unchanged for every other country. The list is in `tools/compat_files.txt`. These copies are tied to 1.20.1: **after a game update, rerun the script.**
  - tank upgrades, MIOs, special projects;
  - agency upgrades, operations;
  - AI templates, faction goals, resource prospecting;
  - shared scripted triggers and effects.

### The 1939 start
Vanilla's 1939 setup completes vanilla U.S. focuses. `tools/gen_tech.py` comments those out of the generated history and instead completes the 24 focuses of this tree that had happened by January 1939:
- the New Deal branch through the 1938 spending program;
- the court fight of 1937, which was lost;
- the Quarantine Speech and the moral embargo;
- the Second Vinson Act, the Air Corps expansion, and the mobilization plans.

The flag `USAR_1939_start` sets the meters to late-1938 values (depression 40, intervention 25, Congress 45).

### New-game screen (`tools/gen_bookmarks.py`)
The 1936 and 1939 bookmarks show this mod's U.S. description, its starting spirits and three of its own focuses. The two depression/politics spirits shown there are display-only copies of the dynamic modifiers at their starting values. A bookmark file can't be patched in part, so both vanilla bookmark files are overridden with only the USA entry changed.

### Art (`tools/make_art.py`, `tools/make_portraits.py`)
- Focus icons and event pictures are made from public-domain photos (Library of Congress, NARA, Wikimedia Commons PD only). Sources are in `usa_rework/CREDITS.md`.
- Character portraits are real public-domain photographs. Sources are in `usa_rework/CREDITS_PORTRAITS.md`.
  - Where a vanilla U.S. character had its own painted portrait, the photo replaces that texture at the same path.
  - Where a character used a shared generic portrait, it is pointed at a new sprite. Vanilla characters are repointed in a generated copy of `common/characters/USA.txt`.

## Tools
- `python3 tools/validate.py usa_rework <path-to-1.20-script-docs>` checks:
  - brace balance;
  - focus prerequisites, overlapping focuses and prerequisite order;
  - references to ideas, events, scripted effects and focuses;
  - every modifier name against the game's 1.20 modifier list;
  - effect and trigger names;
  - missing or duplicate English text.
- The generators rewrite their own files. Edit the tables in them, not the generated files.
- Run order: `gen_meters` → `gen_lendlease` → `gen_military` → `gen_postwar` → `gen_atomic` → `gen_nuremberg_loc` → `gen_tech` → `gen_tech_1950` → `gen_tech_years` → `gen_designs` → `gen_dlc_extras` → `gen_compat` → `gen_congress` → `gen_bookmarks` → `focus_layout` → `gen_readable` → `gen_ai_weights` (one generated `ai_will_do` line per focus: research slots, then industry and mobilization, then opinion and military) → `make_art` (it rewrites focus `icon =` and event `picture =` lines) → `gen_atomic_ui` (`python3 -I tools/gen_atomic_ui.py <art dir>`; reads the downloaded photos) → `make_portraits` → `gen_loc_copies` (copies all English loc to the other 9 game languages, so non-English players see English text instead of raw keys) → `validate`.

## Steam Workshop
- **First upload:** in the Paradox launcher, go to Mods → Upload Mod. The thumbnail is `usa_rework/thumbnail.png`; the description is `workshop_description.txt`. The launcher then writes `remote_file_id` into the installed `descriptor.mod`.
- **Updates:**
  - Copy the mod with `sh tools/sync_install.sh`, not a plain rsync. The launcher's upload made its own descriptor (`mod/American Renewal - USA Rework.mod`) and loads the folder it names; the script copies into that folder and keeps the Workshop id (also stored in `usa_rework/descriptor.mod`).
  - Raise `version=` in `usa_rework/descriptor.mod`.
  - Upload again from the same launcher screen, with change notes.

## Verify in game
- **`USAR_infantry_equipment_4/5` warning:** error.log says they are not in `script_enum_equipment_bonus_type`. That enum is documentation only (vanilla `common/script_enums.txt`); overriding the whole file for it is not worth the patch risk.
- **Designs** are only created in a running game. Check the designer after *The M4 Sherman* or *The Fletcher Class*.
- **Cosmetic warning:** `basic_machine_tools` and `tech_special_forces` report extra XOR paths. Those are the added links to the U.S. twins. XOR still works, but only one pair is drawn with the XOR marker.
- **`allow_branch` with `original_tag`:** vanilla only uses `has_dlc` there. If the USA sees both trees (or neither), this is the cause.
- **Vanilla events that grant vanilla techs to the USA** would give the old tech on top of its twin. Tech sharing between allies uses different IDs for the USA.
- **Event pictures:** `GFX_report_event_generic_read_write`, `_journalists_speech`, `_generic_factory`. Custom art is a TODO anyway.
- **Spirit icons:** `GFX_idea_generic_bombing` and `GFX_idea_generic_democratic_drift_bonus`.
- **Variable display:** percent formatting such as `[?USAR_eto_escort|%0]` in text.
- **Dynamic modifiers on another country:** `add_dynamic_modifier = { ... scope = ROOT }` on GER/JAP must read the variables stored on USA.
- **Solomon Islands (state 634):** its owner differs between versions (AST or ENG). The checks use "Allied-controlled", so either works.

## Readable focuses and requirements

`tools/gen_readable.py` runs after every generator, so it sees their output:
- **Requirements:** every `available` block in the focus file and in our decision files is rewritten. Each variable, flag, state-controller or scripted-trigger check becomes a `custom_trigger_tooltip` with a plain sentence, for example "Interventionist sentiment is at least 30 (now 15)". A new flag or variable without a text in its tables stops the script, so nothing reaches the player as raw script.
- **Names:** 97 minor focuses get names that say what they do. These names are written to `localisation/english/replace/`. The historical name heads each description, and the historical text follows unchanged. Major focuses and named equipment keep their historical names. Edit the historical names and descriptions in their usual files, and the plain names in `RENAME`.

## Balance notes (0.2.0)

- **Research slots:**
  - Organize Defense Research (NDRC): 70 days, from June 1940, or earlier if at war or with Intervention 35+.
  - Mobilize American Science (OSRD): 70 days, from June 1941, or earlier if at war.
- **Rearmament focuses** need Interventionist sentiment, or war:

  | Focuses | Intervention needed |
  |---|---|
  | Mobilize Industry for Defense, West Coast Shipyards | 25 |
  | Very Heavy Bomber Program, Two-Ocean Navy | 30 |
  | Government-Built Defense Plants | 35 |
  | Mass-Produced Cargo Ships | 40 |
  | A Bomber Assembly Line | 45 |

- **Balance the Budget vs Prime the Pump** (0.2.2): Prime the Pump costs 50 PP and 5 Congress, cuts Depression by 10 and prevents the Roosevelt Recession (+10 or +20 Depression). Balance the Budget gives 150 PP and 15 Congress, enough to pay for the Public Works and Fireside Chat decisions that win back those 20 Depression points (they were 100 PP and 10 Congress, which made it a trap).
- **Historical war entry** (`events/USAR_war_entry_events.txt`, game rule `USAR_war_entry`): from 7 Dec 1941 an AI Japan at war attacks the USA once `USAR_oil_embargo_spirit` is on Japan (from 1942 without it if the USA is AI): usar.35 (hidden) → usar.37 (Pearl Harbor: *The Pacific Fleet Crippled* for a human USA, vanilla `JAP_day_of_infamy_2` for 180 days for an AI USA) → usar.33; usar.36 four days later has an AI Germany and Italy at war with the Allies declare war. Human-played Axis countries are never forced. Rule option FREE turns it off.
- **Congress at elections**: `USAR_congress_from_seats` caps any one seat change at 10 points of the meter and sets the seats back from the capped value.
- **AI weights for decisions**: `tools/gen_ai_weights.py` also replaces the `ai_will_do` of the decisions in its `DECISIONS` table.
- **Miracle of Production** needs War mobilization 80. The required focus path gives 60; the other industry focuses give up to 30 more, and the war production decisions add 3 to 10 each.
- **Destroyers for Bases** needs Britain at war with anyone. It is skipped if Britain is gone or has capitulated, so Lend-Lease can't be locked out.
- **Buffs:**
  - FBI Counter-Espionage: −50% subversion, +20% detection of enemy operatives, +2% stability.
  - Honor the Infantry: +10% morale, +3% organization.
  - Airborne Divisions: +10% special forces cap, +5% special forces attack and defense.

## License
Source available, not open for reuploads: you may read, learn from, patch and fork it to contribute, but reuploading or reusing substantial parts in another published mod needs permission. See [LICENSE](LICENSE). Workshop page: https://steamcommunity.com/sharedfiles/filedetails/?id=3850515343
