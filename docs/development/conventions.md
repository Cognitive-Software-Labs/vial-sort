# Development conventions

## Scope

This record owns the project's conventions that cut across topics. Today that is two lists: the [terms](#terms) that have more than one name, or whose words on the website differ from the names in the data and code, and the [colours of the documentation's figures](#colours-in-the-documentations-figures). Each term is defined in the record linked beside it; this list defines nothing itself. A rename changes this list first, then every surface: records, website pages, components, scripts and data labels.

## Terms

### One meaning, several names

The term in the first column is the one records and pages use. The words in the last column are the other names it stands for.

| Term | Defined in | Other names it replaces |
|---|---|---|
| Command | [Task and rig, the task](../topics/task-and-rig/task-and-rig.md#the-task) | "prompt" |
| Score | [Evaluation, the score of a run](../topics/evaluation/evaluation.md#the-score-of-a-run) | "total accuracy" in the evaluation record's terms; key `total` in `src/lib/score.ts` |
| Picked up the right vial | [Evaluation, the three outcome stages](../topics/evaluation/evaluation.md#the-three-outcome-stages) | data key `grasped_right` |
| In the asked slot | [Evaluation, the three outcome stages](../topics/evaluation/evaluation.md#the-three-outcome-stages) | data key `released`; outcome `placed` in the operator's notes as parsed by `scripts/notes_to_yaml.py` |
| Picked up, not in the asked slot | [Evaluation, the three outcome stages](../topics/evaluation/evaluation.md#the-three-outcome-stages) | data key `carried` |
| Never picked it up | [Evaluation, the three outcome stages](../topics/evaluation/evaluation.md#the-three-outcome-stages) | data key `no_grasp` |
| Overhead, Across the table, Near table level, From the side, On the gripper | [Task and rig, the five cameras](../topics/task-and-rig/task-and-rig.md#the-five-cameras) | recording keys `top_down`, `left_top`, `left_bottom`, `right`, `wrist`; "Near eye level" for `left_bottom` until Sari Abdan's decision of 2026-12-03 |
| Green, the third vial colour | [Task and rig, the vials](../topics/task-and-rig/task-and-rig.md#the-vials) | "dark green" and "lime"; the drawing key `lime` and the colour variable `--vial-lime`, renamed `green` and `--vial-green` on Sari Abdan's decision of 2026-12-03 |
| Set aside for the offline check | [Models, Isaac 0.5 Expert](../topics/models/models.md#isaac-05-expert) | "held out" for the 8 demonstrations left out of Isaac 0.5 Expert's training copy, and the set name `vial-sort-slots-220 minus 8 held out`, until Sari Abdan's decision of 2026-12-04 |

The data keys `released` and `carried` are kept on purpose, "so older data and code keep working" (`scripts/build_data.py`). The recording keys of the cameras are kept because they name the streams in the recorded datasets. Records name a key in code formatting where they mean the key.

### "Held out": decided 2026-12-04

"Held out" had two meanings: rack slots never demonstrated on purpose, in the glossary (`src/lib/glossary.ts`) and the [evaluation record](../topics/evaluation/evaluation.md#terms), and 8 demonstrations left out of Isaac 0.5 Expert's training copy, in `models.yaml` and the data made from it. Sari Abdan decided on 2026-12-04 that the slots keep the term, in their words: "held our is the slots only (recommentded)".

- "Held out" means only the slots: slots 2 and 5 are never a source, and slots 2, 4 and 5 never a destination.
- The 8 demonstrations are "set aside for the offline check". The set name became `vial-sort-slots-220 minus 8 set aside for the offline check` in `scripts/build_data.py` (`WS212_SET`) and `models.yaml`, and `src/data/` was rebuilt from them.
- Known weakness: the new name is long, and worklog entries written before the decision keep the old wording, as the worklog is append-only.

## Colours in the documentation's figures

The figures of the documentation site use one colour per meaning on every page; `MEANINGS` in `scripts/docs_figures/core.py` holds the values, taken from the kit's dark palette. The hues follow the website's (`--m-pi05`, `--m-isaac`, `--m-flux` in `src/styles/global.css`), so a model family has the same colour on both sites.

| Colour | Meaning |
|---|---|
| Blue | π0.5 models |
| Violet | Isaac 0.5 models |
| Orange | FLUX 3 Action models |
| Teal, the accent | the one series of a figure that shows a single kind |
| Grey | shared, or not tested |
| Red | a problem, with a label; never a series |

Two runs of one family in one drawing, such as Plain Bagel and Mango Pudding, are told apart by shade: the first in the family's colour, the second in a darker shade of it (for π0.5, `#79c0ff` and `#388bfd`), each named in text. Plain Bagel, π0.5 A, is the first wherever the two meet, and Mango Pudding, π0.5 B, is in the darker shade on every figure, even alone. Runs that stand in their own named rows, such as one bar per model with the name beside it, all take the family's colour.

Trained and held-out rack slots are told apart by fill, never by hue: trained slots solid, held-out slots hatched with a dashed edge, untried slots a dashed grey outline. Blue and violet are close for a reader with a colour deficiency, so every π0.5 and Isaac mark is named in text as well. Proposed by the assistant on 2026-12-12 with the rebuild of the documentation, from the website's hues, and approved by Sari Abdan on 2026-12-13, in their words: "approve the colours" ([who the documentation is for](../PROJECT_CONTEXT.md#project-choices)). The sidebar colour of the Related work group, gold (`#e6cf5c` in `docs/site/site.toml`), was approved the same day: "gold is ok".
