# Development conventions

## Scope

This record owns the project's conventions that cut across topics. Today that is one list: the [terms](#terms) that have more than one name, or whose words on the website differ from the names in the data and code. Each term is defined in the record linked beside it; this list defines nothing itself. A rename changes this list first, then every surface: records, website pages, components, scripts and data labels.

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
