# C5. Freeze record

**Frozen at 2026-11-29 13:25:17 +0530**, before any statistic of a real split was computed for any test animal.

The digests of all 50 frozen files are in `frozen_digests.json`. `code/run_stage.py` checks every one of them before it runs and refuses to run if a file has changed or is missing.

## What is frozen

- The protocol, second draft, after two review passes (`PROTOCOL.md`).
- The measure, the loaders and the test runner (`code/c5/`, `code/run_stage.py`).
- The controls made before the freeze and their outputs (simulated controls, gates, structure gate, dry run on coin-flip scrambles, reference values on the discovery animals).
- The review and the answers to it.
- Every raw data file, including the discovery tables the test uses to define the newborn's connections.

## Digests (SHA-256, shortened here, full in `frozen_digests.json`)

| File | Digest |
| --- | --- |
| `PROTOCOL.md` | `666e034ac8e612c3…a507` |
| `requirements.txt` | `db60574363dd742b…d051` |
| `code/c5/__init__.py` | `e3b0c44298fc1c14…b855` |
| `code/c5/datasets.py` | `f29713493e8e669b…61a3` |
| `code/c5/measure.py` | `90ce050ebd4e5b45…1cbf` |
| `code/c5/worm.py` | `939fb227906e3122…523e` |
| `code/run_stage.py` | `98eb66dbab2fdfa1…c9c0` |
| `code/gates.py` | `9f25c87a6d22c956…358a` |
| `code/structure_gate.py` | `18ef9e570d0d9f4f…98df` |
| `code/dry_run.py` | `0324b8226c853c9f…6ad2` |
| `code/simulate_controls.py` | `1c02aecfa00861d7…aae3` |
| `code/discovery_core.py` | `f72c874c6062826d…3352` |
| `code/explore_core.py` | `2f5d662bff0c97e0…bfba` |
| `results/simulated_controls.json` | `0c03ca4ad9be825f…ecc0` |
| `results/gates.json` | `5ffff2e342d9e837…7948` |
| `results/structure_gate.json` | `c2fb82fa75ebf83b…a6c8` |
| `results/dry_run.json` | `c29e12753f6cdcb4…ea03` |
| `results/discovery_core.json` | `1324ad1ebb14cfba…9419` |
| `results/explore_core.json` | `8d801a1f576bea19…66cc` |
| `REVIEW-before-freeze.md` | `3dad35c3f1ecf027…c5d0` |
| `REVIEW-answers.md` | `b9bd5fa58715abde…c687` |
| `NOVELTY.md` | `eee747521fb5e8da…f9a3` |

**Raw data files (28).**

| File | Digest |
| --- | --- |
| `data/raw/dauer-yim2024/230724_neurontype_revised.csv` | `81450c3ee4c7ae42…3025` |
| `data/raw/dauer-yim2024/LRDV_info.csv` | `e639ac87090fd2eb…b6bb` |
| `data/raw/dauer-yim2024/total_synapses_expanded_new.xlsx` | `94b17e0d6e897bef…28c7` |
| `data/raw/flylarva-winding2023/G_edgelist.txt` | `4f1e576776a1a02d…d216` |
| `data/raw/flylarva-winding2023/meta_data.csv` | `9f393b4c481d3192…85f4` |
| `data/raw/nemanode/datasets.json` | `b5734d75c084e760…21f6` |
| `data/raw/nemanode/neurons.json` | `c780e0b7cab28b31…5492` |
| `data/raw/nemanode/understanding-nemanode-data.md` | `ed475c567082c6f8…c86a` |
| `data/raw/nemanode/white_1986_jsh.json` | `ac251c32cfbc3f3e…6dd4` |
| `data/raw/nemanode/white_1986_n2u.json` | `ba949e1e17660200…a5d4` |
| `data/raw/platynereis-veraszto2024/Supplementary_File1.csv` | `c8cce6dfc4d8f2c4…ee88` |
| `data/raw/platynereis-veraszto2024/full_connectome_adjacency_matrix.csv` | `889422d55c009ccc…dc6c` |
| `data/raw/platynereis-veraszto2024/neuron_names.txt` | `eca3f5984019eaf2…61b5` |
| `data/raw/pristionchus-cook2025/README.md` | `3ba0f11a65c35ef9…0e73` |
| `data/raw/pristionchus-cook2025/s14_syn_05_24_24.csv` | `45e1b37567c71cc9…c658` |
| `data/raw/pristionchus-cook2025/s14_syn_edges_05_24_24.csv` | `730611fbf92a8707…2175` |
| `data/raw/pristionchus-cook2025/s15_syn_05_24_24.csv` | `54104775aa659321…d6be` |
| `data/raw/pristionchus-cook2025/s15_syn_edges_05_24_24.csv` | `cc588a15d95f2674…1cf5` |
| `data/raw/witvliet2021/_neurons.csv` | `2189e2ee262a1d1a…491d` |
| `data/raw/witvliet2021/synapse_list.csv` | `36c431f25e72cd82…9340` |
| `data/raw/witvliet2021/nemanode/witvliet_2020_1.json` | `50b3e052e55dbd45…6d78` |
| `data/raw/witvliet2021/nemanode/witvliet_2020_2.json` | `dd0f45f0762eb921…22c3` |
| `data/raw/witvliet2021/nemanode/witvliet_2020_3.json` | `3ba7f6619c169363…adfd` |
| `data/raw/witvliet2021/nemanode/witvliet_2020_4.json` | `4394d09c16318be6…7f7f` |
| `data/raw/witvliet2021/nemanode/witvliet_2020_5.json` | `54957f08f53b48c1…ab69` |
| `data/raw/witvliet2021/nemanode/witvliet_2020_6.json` | `9068c14e4c40b689…dd4d` |
| `data/raw/witvliet2021/nemanode/witvliet_2020_7.json` | `350b247214763fe6…fbae` |
| `data/raw/witvliet2021/nemanode/witvliet_2020_8.json` | `465aeb3c1f42d842…7033` |

## What had been seen of the test animals at the freeze

File layouts, cell names and structural counts (`results/structure_gate.json`). One run of the whole test with every split replaced by a coin flip (`results/dry_run.json`). Nothing else. The reviewer worked under the same rule and says so in both passes of the review.

## The test. Outputs as they came back

The test ran once, at 2026-11-29 13:25:37 +0530, in 7.9 seconds on the laptop inside the memory cage. `results/stage_A.json` was made read-only at once.

| File | SHA-256 |
| --- | --- |
| `results/stage_A.json` | `f3ffeba37bbeba6fb337132e135bf260bf514573031f620d762b5325c24ed4c4` |
| `logs/stage_A.log` | `3884f996be8757a207773c4a4d75a9e1da8d2c6267eb647ece2d0016a93f4ace` |

## Added after the test

| File | What | SHA-256 |
| --- | --- | --- |
| `code/posthoc_size_balance.py` | Post hoc. Question and reading written before it ran | `42120b3880961a201644b3bacc309787079e7a20e004e1b32a8069fcb6913ba3` |
| `results/posthoc/size_balance.json` | Its output | `6410b1be06feaa2be8295b7471b55ca0abfb6bb8915a7da431abca8113595d47` |
| `code/make_report.py` | Writes the report from the saved outputs | `0baf05dcb3f1ca87718a94b7d95f8a8542688acbccd308cdd1fe5c32c217f2e6` |

## Amendment 1. Freeze

**Frozen at 2026-11-29 15:33:55 +0530**, before any statistic of a real left and right split of the machine counts or of the control counts was computed.

The digests of all 39 files are in `frozen_amendment1.json` (its own SHA-256 is `696a52e584bcd2d69b4924ea78e763e10aea5a73832e914266a020720dc5ccd9`). `code/machine_test.py` checks every one before it runs and refuses to run if a file has changed or is missing.

**What is frozen.** The amendment and the protocol. The measure and the loaders (`code/c5/`). The detector scripts, the detector's weights and its output for the whole nerve ring (`data/machine/dataset6/`, 20 files). The calibration script and its output. The test script. The scrambled dry run's output. The authors' tables for this animal.

**What had been seen at this freeze.** The hand counts of this animal, which are discovery data. The detector's agreement with the hand marks, the cell names and the partner rule (`results/machine/calibration.json`), none of which compares left with right. One run of the test code with every machine and control split replaced by a coin flip (`results/machine/dry_run.json`). Nothing else.

| File | Digest |
| --- | --- |
| `AMENDMENTS.md` | `7440eb65e7d096d7…a505` |
| `PROTOCOL.md` | `666e034ac8e612c3…a507` |
| `code/c5/__init__.py` | `e3b0c44298fc1c14…b855` |
| `code/c5/datasets.py` | `f29713493e8e669b…61a3` |
| `code/c5/machine.py` | `1a84c4b44872b4b0…0e1e` |
| `code/c5/measure.py` | `90ce050ebd4e5b45…1cbf` |
| `code/c5/worm.py` | `939fb227906e3122…523e` |
| `code/machine_detect.py` | `934f4b3346779acd…cc34` |
| `code/modal_detect.py` | `945dc28cfd039361…9499` |
| `code/pilot_detector.py` | `6b182082c8cb6104…6a26` |
| `code/machine_calibrate.py` | `136bdc94f264f93f…438a` |
| `code/machine_test.py` | `66cf90df68e73641…6955` |
| `data/machine/dataset6/z000.npz` | `efae6a5a68bd4ecf…410e` |
| `data/machine/dataset6/z016.npz` | `c91d4a78b01fb403…1a65` |
| `data/machine/dataset6/z032.npz` | `eb9c4c8eefa98d2f…0f9e` |
| `data/machine/dataset6/z048.npz` | `b9879cec4075b538…6492` |
| `data/machine/dataset6/z064.npz` | `3ca87422b0691fae…9c82` |
| `data/machine/dataset6/z080.npz` | `b2888c6ca5b4a34c…c25a` |
| `data/machine/dataset6/z096.npz` | `ae370883ea5ae965…e1e0` |
| `data/machine/dataset6/z112.npz` | `6bb09dc243d2c8e6…4089` |
| `data/machine/dataset6/z128.npz` | `e4cde3a9af51cd56…64e3` |
| `data/machine/dataset6/z144.npz` | `d618634316d6678d…19b6` |
| `data/machine/dataset6/z160.npz` | `d8e97a37265616d3…debc` |
| `data/machine/dataset6/z176.npz` | `f9050a7987b474ae…8464` |
| `data/machine/dataset6/z192.npz` | `629366bfeafb18b2…8595` |
| `data/machine/dataset6/z208.npz` | `d3e787007149a17b…d52c` |
| `data/machine/dataset6/z224.npz` | `5cec20cf47ee3831…fc56` |
| `data/machine/dataset6/z240.npz` | `6ddf1e55aca998e6…1558` |
| `data/machine/dataset6/z256.npz` | `66992a2267df661c…9eee` |
| `data/machine/dataset6/z272.npz` | `5ee61b270ba32053…17f7` |
| `data/machine/dataset6/z288.npz` | `e98c40f5ab4177f2…5843` |
| `data/machine/dataset6/z304.npz` | `9b969ab9dc0bc92d…1a15` |
| `results/machine/calibration.json` | `16986fe6ead47e77…bf34` |
| `data/raw/witvliet2021-github/Dataset6_synapses.json` | `b1c973b4b7ec60f7…4dd0` |
| `data/raw/witvliet2021/_neurons.csv` | `2189e2ee262a1d1a…491d` |
| `data/raw/witvliet2021/synapse_list.csv` | `36c431f25e72cd82…9340` |
| `third_party/Cnapse/Cnapse/models/model206000.chkpt` | `5ce667732511533e…4028` |
| `results/posthoc/pilot_detector.json` | `ca0a6c91e761be4d…1151` |
| `results/machine/dry_run.json` | `c06b101ccb8d679f…36ca` |

## Amendment 1. The test. Output as it came back

The test ran once. It was started at 15:33:58 and wrote its output at 2026-11-29 16:41:05 +0530, after 67 minutes on the laptop inside the memory cage. `results/machine/test.json` was made read-only at once.

| File | SHA-256 |
| --- | --- |
| `results/machine/test.json` | `15accfe5ab7e08de8c0eef4799a3217cc21b582ce69525eaa66347c7743b89f2` |

## After the test of Amendment 1 (post hoc, Dataset 6)

Three analyses of Dataset 6 were made after `results/machine/test.json` existed. They are post hoc. Their outputs were made read-only when written.

| File | What | SHA-256 |
| --- | --- | --- |
| `code/posthoc_found_marks.py` | Post hoc. Do the hand marks the detector finds keep the regularity? Question and reading written before it ran | `22f2a80211debce8c68af540830afcfd014df83b7930455fd5158b5c5e36c31b` |
| `results/posthoc/found_marks_dataset6.json` | Its output | `261785484f8e5fc7a9a77567ce04664a18314d04f37b0887cf5ec31dc5bc8ebc` |
| `code/dev_units_dataset6.py` | Post hoc trace of the steps from hand marks to machine synapses | `06a191513ab5b3d0c2a448987f9e1827e731061989c9f0ca5540f6ff50477991` |
| `results/posthoc/dev_units_dataset6.json` | Its output | `fa9ea0a0c0ceb3909e2514c41ee66e8a590aa9638db0e4f5ed7535a677340ed7` |
| `results/machine2/units_dataset6.json` | Joining settings for Dataset 6, chosen without left and right | `5e0e347496c4325f335fcfc8fe6fb11b7997024962d0f53ce31c3823ea9f93e0` |
| `results/posthoc/joined_units_dataset6.json` | Post hoc. The joined count on the development animal | `6ea27a854bf98ecfb4d2ea1b52e7b09177051d4c37152e9ffe76d977992a3f29` |

## Amendment 2. Freeze

**Frozen at 2026-11-29 19:31:35 +0530**, before any statistic of a real left and right split of a machine count or of a control count was computed for any of the five new animals.

The digests of all 197 files are in `frozen_amendment2.json` (its own SHA-256 is `f0581210b9123ec7a69a56a4205ba17fb49bda94d64b2bfa816c44213f0c2170`). `code/x_test.py` checks every one before it runs and refuses to run if a file has changed or is missing.

**What is frozen.** The amendment with its dated additions, Amendment 1 and the protocol. The measure and the loaders (`code/c5/`, `code/c5x/`). The detector script, the two calibration scripts, the test script and the level check. The detector's weights and its output for six animals (`data/machine/dataset6/` 20 files, `data/machine2/dataset2/` 16 files, `data/machine2/dataset3/` 14 files, `data/machine2/dataset4/` 17 files, `data/machine2/dataset5/` 40 files, `data/machine2/dataset8/` 40 files). Every calibration output of both kinds. The scrambled dry run and the level check. The post hoc analyses of Dataset 6 and the result of Amendment 1. The authors' tables.

**What had been seen at this freeze.** The hand counts of all six animals, which are discovery data. The result of Amendment 1 and three post hoc analyses of Dataset 6. For the five new animals, the detector's agreement with the hand marks, the cell names, the partner rules and the joining settings, none of which compares left with right. One run of the test code with every machine and control split replaced by a coin flip (`results/machine2/dry_run.json`). A check of the verdict rule on coin-flip scrambles of the hand totals (`results/machine2/level_check.json`). Nothing else.

| File | Digest |
| --- | --- |
| `AMENDMENT-2.md` | `e7023e8fb30fbe23…4e8a` |
| `AMENDMENTS.md` | `7440eb65e7d096d7…a505` |
| `PROTOCOL.md` | `666e034ac8e612c3…a507` |
| `frozen_amendment1.json` | `696a52e584bcd2d6…ccd9` |
| `code/c5/__init__.py` | `e3b0c44298fc1c14…b855` |
| `code/c5/datasets.py` | `f29713493e8e669b…61a3` |
| `code/c5/machine.py` | `1a84c4b44872b4b0…0e1e` |
| `code/c5/measure.py` | `90ce050ebd4e5b45…1cbf` |
| `code/c5/worm.py` | `939fb227906e3122…523e` |
| `code/c5x/__init__.py` | `e3b0c44298fc1c14…b855` |
| `code/c5x/animals.py` | `6f0f5671f6c72e7e…a0aa` |
| `code/c5x/found.py` | `07c40295e0d7aadb…b128` |
| `code/c5x/units.py` | `20d3c1a452006a19…6b30` |
| `code/c5x/vol.py` | `ac6a4a1129ac600e…944f` |
| `code/x_detect_modal.py` | `45fade0af5af2ff2…177d` |
| `code/x_calibrate.py` | `17eb9e915d01adaa…735c` |
| `code/x_calibrate_units.py` | `b7092e7952661d94…0f08` |
| `code/x_test.py` | `96875d3f277888ac…d3ce` |
| `code/x_pilot_check.py` | `f16cac66d6ef2831…61bf` |
| `code/x_level_check.py` | `7d7738065e95b3da…b030` |
| `results/machine2/level_check.json` | `6fa4008f40f3a0f1…0343` |
| `code/posthoc_found_marks.py` | `22f2a80211debce8…c31b` |
| `code/dev_units_dataset6.py` | `06a191513ab5b3d0…7991` |
| `results/posthoc/found_marks_dataset6.json` | `261785484f8e5fc7…8ebc` |
| `results/posthoc/dev_units_dataset6.json` | `fa9ea0a0c0ceb390…0ed7` |
| `results/posthoc/joined_units_dataset6.json` | `6ea27a854bf98ecf…3f29` |
| `results/machine2/units_dataset2.json` | `f57992ead3c75980…c168` |
| `results/machine2/units_dataset3.json` | `187e0e8f687b9937…765a` |
| `results/machine2/units_dataset4.json` | `f5bcea04ec16b6c4…63d1` |
| `results/machine2/units_dataset5.json` | `628122ad50dbff33…3ef8` |
| `results/machine2/units_dataset6.json` | `5e0e347496c4325f…93e0` |
| `results/machine2/units_dataset8.json` | `7973c85c9513724c…a966` |
| `results/machine2/calibration_dataset2.json` | `c487922d87556c87…960e` |
| `results/machine2/calibration_dataset3.json` | `a03e2058a009f6e8…8e18` |
| `results/machine2/calibration_dataset4.json` | `8f7d2b2c394c2158…707f` |
| `results/machine2/calibration_dataset5.json` | `79ad60c999ebe1b5…25b5` |
| `results/machine2/calibration_dataset8.json` | `425fbb5788f04d49…d743` |
| `results/machine/calibration.json` | `16986fe6ead47e77…bf34` |
| `results/machine2/dry_run.json` | `5578ca8303ca59f2…2d00` |
| `results/machine2/pilot_blocks.json` | `1aae7b4b8fdad74e…9002` |
| `results/machine/test.json` | `15accfe5ab7e08de…89f2` |
| `data/raw/witvliet2021-github/Dataset6_synapses.json` | `b1c973b4b7ec60f7…4dd0` |
| `data/raw/witvliet2021-github-others/Dataset2_synapses.json` | `f9f3a145238bcef8…731a` |
| `data/raw/witvliet2021-github-others/Dataset3_synapses.json` | `85a29d9bbed6704d…7f9c` |
| `data/raw/witvliet2021-github-others/Dataset4_synapses.json` | `3a415a13357a4e6c…a05e` |
| `data/raw/witvliet2021-github-others/Dataset5_synapses.json` | `d31f144fec7ed720…52a0` |
| `data/raw/witvliet2021-github-others/Dataset8_synapses.json` | `234ff5d5e88d0043…4282` |
| `data/raw/witvliet2021/_neurons.csv` | `2189e2ee262a1d1a…491d` |
| `data/raw/witvliet2021/synapse_list.csv` | `36c431f25e72cd82…9340` |
| `third_party/Cnapse/Cnapse/models/model206000.chkpt` | `5ce667732511533e…4028` |

The 147 detector output files are listed with their digests in `frozen_amendment2.json` only.

## Amendment 2. The first run stopped with an error. Second freeze

**First run.** Started at 19:31:35 on 29 November 2026 under the record above. It stopped at 20:49 with a programming error at its last stage. No result file was written and no value of a left and right comparison was printed or seen. Its log is kept as `logs/x_test_run1_stopped.log`.

**Correction.** One lookup in `code/c5x/found.py`, under the dated note `AMENDMENT-2-NOTE-1.md`. It was checked on Dataset 6 against the saved output and on the four animals with shuffled found flags (`code/tools/check_note1_correction.py`).

**Second freeze.** 2026-11-29 21:15:59 +0530, 202 files. The first record is kept with its bytes unchanged under the name `frozen_amendment2_run1.json`. The second record carries the old name `frozen_amendment2.json`, because the unchanged test code reads the record by that name. A script compared the two records. One digest changed, that of `code/c5x/found.py`. No file left the list. Five were added.

| File | SHA-256 |
|---|---|
| `frozen_amendment2_run1.json` (first record) | `f0581210b9123ec7a69a56a4205ba17fb49bda94d64b2bfa816c44213f0c2170` |
| `frozen_amendment2.json` (second record) | `cfce612f6473beaf88550e7026a490e302d03bb4f49a9ec681927429f180e0a8` |
| `code/c5x/found.py` as first frozen | `07c40295e0d7aadbfda4f6d4616aa4c06d2fdfc023dd681a4ee71e2c43fdb128` |
| `code/c5x/found.py` corrected | `5d3e1908b5459f3a4f9b668bdbd8c7b813d1e9e7eb83646b3b49f482ae3b48a8` |
| `AMENDMENT-2-NOTE-1.md` | `c8cd71afd179b2df8d99662021aa94c214ccdb1eaa5c2c9ba90d3fef312b05dc` |
| `logs/x_test_run1_stopped.log` | `c8414524f975357997df20ee5e9cc99b6d2699a3af46542c489397a1ea948727` |
| `code/tools/check_note1_correction.py` | `edc2bd731020f633bcc6e1057d17ec6ab277894cbdbad14b76a8808b8f8bf7d4` |
| `logs/check_note1_correction.log` | `66f3510422d24e09dd56069b93e39077b21db5615940f52fc647b7f9a78e09f9` |

**Second run.** Started at 21:15:59 as the unit `c5-x-test-2`, with the same test code and the same seed. It is the only run that produces a result.

## Amendment 2. The test. Output as it came back

The second run started at 21:15:59 and wrote its output at 22:36 on 29 November 2026, after 81 minutes on the laptop. The file was made read-only at once and is never overwritten.

| File | SHA-256 |
|---|---|
| `results/machine2/test.json` | `a72d3c0db905a634e6d7a08df387c42166b470090837ad69c6e8919bd5ccb5d3` |
| `logs/x_test_run2.log` | `cc9f5a692cf045721cf0a37a498b28122b32fd394f39304f5c48c98204ee0434` |

## Amendment 6. A second kind of animal. Freeze and test

**Freeze.** 2026-11-30 01:19:27 +0530, 433 files, 346 of them per-synapse records fetched from the authors' public database. The plan in force is `AMENDMENT-6.md`, the same text as `AMENDMENT-6-final.md`. Draft 1 failed its review and draft 2 passed a second review with fixes. Both reviews, the drafts, the three rounds of rehearsal and the code are in the record.

**What had been seen.** Numbers of cells, pairs and couples, totals of couples and of types, the authors' pairing annotations, positions of synapse markers pooled over both sides, and synthetic splits. No real count of one side had been compared with the other.

**Test.** Run once at 01:19 on 30 November 2026, straight after the freeze. It ended without error. The output was made read-only at once and is never overwritten.

| File | SHA-256 |
|---|---|
| `frozen_amendment6.json` | `b0654248737e00ad20f6d200176ec0ccc3a09d1bfb6b80e2ec3904f77fcb2c17` |
| `results/platynereis/test.json` | `24edf866b6d1378ee32e4d8bccac487f7808eb8c8f587338f1996afbf4d1eb70` |
| `logs/p_test.log` | `3bb62a98b138db61f756447a330e678cb8561a8f8456d9613a748a510d221810` |

## Amendment 5. Count against measured contact. Freeze and test

**Freeze.** 2026-11-30 01:33:42 +0530, 120 files. The plan in force is `AMENDMENT-5.md`, the same text as `AMENDMENT-5-final.md`. Draft 2 passed its review with fixes (`REVIEW-amendment-5.md`). The measured contact of the five animals, the gates, three rounds of rehearsal on synthetic counts, the drafts and the code are in the record.

**What had been seen.** The contact of the five animals by the study's own measure, the gate values, the power of count on contact across couples from real totals, and synthetic counts. No real count of one side, and no real count imbalance, had been related to contact in Datasets 2, 3, 4, 5 or 8.

**Test.** Run once at 01:33 on 30 November 2026, straight after the freeze. It ended without error. The output was made read-only at once and is never overwritten.

| File | SHA-256 |
|---|---|
| `frozen_amendment5.json` | `d4578f9b957ac3934c145551362ab382bc09f6623c8750cdf3a7ffdaf5b8301c` |
| `results/contact2/test.json` | `874f3547278a4bb5d810a6df163fc426f2bb6d8e248a8ff4f30980df2fc391f9` |
| `logs/c_test_real.log` | `51eb8aac885c4099392c9596477575862e8f525fcfed9413aa1708c905709567` |
