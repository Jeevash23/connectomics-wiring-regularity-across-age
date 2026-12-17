# Redactions and changes

Every file in this repository is a byte-for-byte copy of the study's file, except those listed here. Nothing listed here changes a number or a scientific statement. `python code/tools/verify_release.py` checks every file against the freeze records and against this list.

## Files pinned by a freeze record and released as redacted copies

Only paths and identifiers were replaced. The original's SHA-256 is the one in the freeze record.

| File | What was replaced, and with what | SHA-256 of the original (pinned) | SHA-256 of the released copy |
| --- | --- | --- | --- |
| `AMENDMENTS.md` | name of a compute account profile, 1 time, replaced by `<profile>` | `7440eb65e7d096d75323ea8444de9f07099fd7c237b05b9a78c8b034c6fba505` | `fd7d23d07cf1f1d4ce5acf80254fcebe5e3e99d62b8a01addfe72772e8ecd177` |
| `REVIEW-amendment-3.md` | scratch path of a language-model assistant session (user name, session id), 1 time, replaced by `<scratch>/` | `e55bca8d54a0cfee6bcc3f8b8ba962ac72fe45dbcc0c7b1d11bade0bc01f2409` | `202e6eaaf204d30bd3d825b25a9d426a8c820340ae829003489b5bab5406f588` |
| `REVIEW-amendment-5.md` | scratch path of a language-model assistant session (user name, session id), 1 time, replaced by `<scratch>/` | `2d8839ee384625b017cc9b8fe0cf7e10cef4412d0327938d24262877f6bb439e` | `32185da1bceaa7bd879c50a4237a603bc477ca9fe49074eba9e12df75a5bee05` |
| `REVIEW-amendment-6-second-pass.md` | scratch path of a language-model assistant session (user name, session id), 1 time, replaced by `<scratch>/` | `f195187dc704703fb13740fa41f24a228e165c19aaf8a391561fe74601f74efc` | `22c0696cc4ba3eec771084195ece3cebafbd64a2fc1427c185a692cb73b89bdd` |
| `REVIEW-amendment-6.md` | scratch path of a language-model assistant session (user name, session id), 1 time, replaced by `<scratch>/` | `ae511c2d22aea2f2a426ae8f7207f00d6457f6ef8ab5609791563a3e70b5869d` | `fc729b8d65f4d63263b298d107477ee15d6f5e6033cf2e041bbef7363054348e` |
| `REVIEW-before-freeze.md` | scratch path of a language-model assistant session (user name, session id), 1 time, replaced by `<scratch>/` | `3dad35c3f1ecf0278d0b0e1430f16f6e656aaaea0bc0bed15ef04ecbc273c5d0` | `18154c7cfd1e05937b6f0c1a0de7a046afbc9149b98f8c19fd3b27d8ed891165` |
| `code/modal_detect.py` | name of a compute account profile, 2 times, replaced by `<profile>` | `945dc28cfd0393618037a0e24bee5f5711c3dd9f61645a9bcecbfa548c259499` | `01f177b321380d2b0ca12273736eb458a6f1c99c86933121ec8f0b026fce90a1` |
| `code/x_detect_modal.py` | name of a compute account profile, 2 times, replaced by `<profile>` | `45fade0af5af2ff2287dfcbbfcc0bfa8d59469c9ecb6126d53cffe91f6d0177d` | `6062d229771ceb238187c439f4e9eb44bb794de5ce441410b82689d97fca8ba9` |

## Files not pinned by any freeze record and edited for release

Absolute paths were made relative and internal working words were replaced by neutral wording.

| File | What changed | SHA-256 of the study's file | SHA-256 of the released copy |
| --- | --- | --- | --- |
| `AMENDMENT-3.md` | internal process wording replaced by neutral wording (3) | `961ba88761d77b78f950e853cac1236ed95390188ab041a44c55b4b59b4b4ed2` | `a95f0d7387cfd1377229097a17bc739c4c3d0b362757f2dd1f93f2d00bf3f1cb` |
| `DATA-SOURCES.md` | internal process wording replaced by neutral wording (1) | `75a6c2a47d3e7a3101b91c306cadf20560cb360a715119440e90f3e26734fd97` | `537db42257c14a9eb8b6701827a5df72b47c6223086191500fceb0e4475a4cf1` |
| `NOTE-slots-dataset6.md` | file reference updated to the released name (1) | `e4086c7248adffebae98876b1ad87aa194bb8bf5675c8ecb223f59b2be23b375` | `10241a68ab12e2f73cb6c56e439d30bbed5b82452e4c38f54442ce9ec0673e1c` |
| `code/explore_contact_dataset6.py` | internal process wording replaced by neutral wording (1) | `802af34745049492fd3446c2ccecd121a4080479dc16a68dff4c6c982587db86` | `8ea5d000fa9365d7b9e35014edd3a6fa502c78506394b84057c2aa34740eba84` |
| `code/make_report.py` | reads the cost total from results/machine2/compute_cost_total.json instead of the itemised billing record (1); internal process wording replaced by neutral wording (3) | `d2d722a85de22660cc5e9c4c4988fce3f2a8a8f232563fd33d6a8dbedb966fd4` | `310cf4f043b255f3b7648f263c8e960079e12bdea674c188991c67c39416f8ef` |
| `code/posthoc_dauer_units.py` | internal process wording replaced by neutral wording (1) | `42c6cb3d274538a57731c865b5770af426b950c14b85bb20ed96cd65531bb349` | `95be61e77876d11d3ff6ef8e24878a578a7f71e7b0d9a7c6974a30ea1f5298a4` |
| `code/w_test.py` | internal process wording replaced by neutral wording (1) | `31b445e1024dc7a05a9faa02c1d57d1b7a293cc0beb63ae10107bbe5a958b4e8` | `e14266dd3ace1fff96288b46423e99aed3d4b06522c7615508d819f03d6cf7b2` |
| `results/exploratory/slots/register_failed_import.txt` | absolute path of the study folder (user name, home folder) (1) | `c72e6187afdb3d9bedd29cc926a049909c1729ef5fc5973d38d06fc6c84fb65b` | `09d218fff1611920de35b85b473fc5e3d92b3d6f727f352daf44857072a1e504` |
| `reviews/amendment-3/author_check_dataset6.py` | internal process wording replaced by neutral wording (1) | `d7f52a7cb79d111b8abd65c0ebf9d2175bbb22e54c828bebbea7183199470a20` | `cbcdb3f04f7628ad1e0e6a070b89c509cff20c6eb9948b78794f8fbb38abfc3f` |
| `reviews/amendment-3/contact_reproducibility.py` | absolute path of the study folder replaced by a path relative to the script (1) | `4352c99f6bed81d537f4822a3f77e9a873ef338d3201ddbfec9a4be9d9e91226` | `433ee8796cdeedf6e67da53d7a4daa2240cc7c4b94ffb1b4a2f279fcc17b424e` |
| `reviews/amendment-3/ds6_diagnostics.py` | absolute path of the study folder replaced by a path relative to the script (1) | `2e5c806c7114fcccfe9e19c3a943bbfecab367b8d43413e3fe040d95b106ba26` | `3a9ebeb237d9f81494aa38e93e5c5a47737a562a0d0c96ec50d2c93572282072` |
| `reviews/amendment-3/planted_seeds.py` | absolute path of the study folder replaced by a path relative to the script (1) | `91ba15b904fa716d6a5e0debf91351771c1de320c5832611b2645b7de3e8ba01` | `f76a3d9980ea3a1817f2070af62f446841a35c44a69c14a30728077fa1ed96e1` |
| `reviews/amendment-3/sim_k2.py` | absolute path of the study folder replaced by a path relative to the script (1) | `5eeb3473743906b93a286d8f2f1b3f72fc6c48e96a8c45ea3b912c3822efc246` | `cddc9da5379102200715389e8d1caf57d69035dc93dbe01f8e39bfd00b5c9170` |
| `reviews/amendment-5/AMENDMENT-5_draft1.md` | internal process wording replaced by neutral wording (1) | `5bdfecac766d789ff65946f19c9dd0b7dfa3d74b24f36b2c29fa49e7844aa1d5` | `78ab25b679f4bcbedb8a2af12fa34c7e58d233acc49280f6841a378ac1485a83` |
| `reviews/amendment-5/contact_desc.py` | absolute path of the study folder replaced by a path relative to the script (1) | `ba7676412c2bfb50d6a7610fa99820a338464eba893cbd0c4ee0e9c1d6e949b3` | `269994414490d18f5e369d2c10ef1383fedba05ec4b215beae6c3df67d62bfce` |
| `reviews/amendment-5/realpath_d6.py` | absolute path of the study folder replaced by a path relative to the script (1) | `aff78fa4c3df53dc3a8de81064bf0b90cffc82e07673d0413ff08978de7a382f` | `4b7bcca3f2fd8cdede1384efd5a80c02e60a8f70cf01e9074336fc41a7e881b9` |
| `reviews/amendment-5/sim5.py` | absolute path of the study folder replaced by a path relative to the script (1) | `4239b02c9ad5aaaa9ea5408d10739978463077c15beaa1f2891a5731d4e71671` | `4d9077bab270244d4b3d636862a17b20a9a5617c2a71fb2c2166a6d571ba1c52` |

## Files released under another name

| Name in the study | Name here | Why |
| --- | --- | --- |
| `reviews/amendment-3/hub_check_dataset6.py` | `reviews/amendment-3/author_check_dataset6.py` | a file name with an internal working word |
| `results/exploratory/slots/match.log` | `results/exploratory/slots/match_output.json` | run output kept among the results; renamed so that no file ends in .log |
| `results/exploratory/slots/register.log` | `results/exploratory/slots/register_output.json` | run output kept among the results; renamed so that no file ends in .log |
| `results/exploratory/slots/register_failed_import.log` | `results/exploratory/slots/register_failed_import.txt` | run output kept among the results; renamed so that no file ends in .log |

## Generated for the release

- `REPORT.md` is written by `code/make_report.py` from the released outputs. The study's own report differs only in the wording changes of `code/make_report.py` listed above.
- `results/machine2/compute_cost_total.json` holds the one number the report uses from the compute provider's billing record. The itemised record is not released.

## Pinned files that are not in this repository

- **Third-party data** (`data/raw/`, `third_party/`). Fetched by `code/fetch_data.py` from the pinned sources in `data/MANIFEST-sources.tsv`, which checks each digest.
- **Detector outputs** (`data/machine/`, `data/machine2/`). In the attachment `detector-outputs.tar.zst`. See `data/DERIVED.md`.
- **Run transcripts** (`logs/*.log`). Console logs of the runs. They are working files and are not released. The results they accompany are released, and the test outputs match the digests recorded in `FROZEN.md`.

## A recorded digest that no longer matches

- `code/make_report.py` is not pinned by a freeze record, but `FROZEN.md` gives the digest of its first version, written after the test of stage A. The script was extended in the study as each later result came in, and its released copy also carries the wording changes listed above. So it does not match that early digest.

## The paper

- `paper/` holds version 6 of the paper as it is in the study (`paper/v6/`), copied without change.
