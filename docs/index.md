# Documentation reading index

[Project context](PROJECT_CONTEXT.md) owns the repository map, build commands
and project choices. [Task routes](../AGENTS.md) name the guides to read before
each action.

## Current documentation

- [Task and rig](topics/task-and-rig/task-and-rig.md): the task, the arm, the racks, the slots and the cameras.
- [Demonstrations](topics/demonstrations/demonstrations.md): the recorded demonstration sets, their commands and their coverage.
- [Models](topics/models/models.md): every model, what it started from, what it saw and its settings.
- [Training](topics/training/training.md): the training runs, the retrains and the offline probes.
- [Evaluation](topics/evaluation/evaluation.md): how a rollout is run, noted and scored.
- [Results](topics/results/results.md): every run with its counts and score, as a dated snapshot.
- [Related work](topics/related-work/related-work.md): published work on the models, methods, library and arm this project used, on reaching goals the demonstrations never showed, on making more training data from few demonstrations and on how others evaluate, each checked at its source, with licences and numbers for redrawn figures, and set beside the project's records.
- [Architecture](topics/architecture/architecture.md): how the code fits together, written from the code: from a typed command to arm motion for each model family, the data path from the arms to the website, the code map, and how to run a rollout, write the notes, update the site and train.
- [Learning from demonstrations, the basics](topics/methods/learning-basics/index.md): the primer to read first when coming back to the project: demonstrations, what a policy reads and writes, action chunks, fine-tuning, why the training loss is not the arm test, and the held-out slots. It explains ideas the records use and adds no result.
- [Where the project stands](topics/overview/where-it-stands/index.md): the Overview page to read first when coming back: the project in numbers, what the records call fixed, answered and not solved, how far each model family got on the arm, the work owed and what comes next, and which records a person has reviewed. It gathers from the records and adds no status.
- [What was tried, and what came of it](topics/overview/what-was-tried/index.md): every attempt from FLUX 3 Action in September to five cameras in December, with its result, what it showed and what it changed, the comparisons the records make, and the ideas set aside, each linked to the figure with its detail. It gathers from the records and adds no result.
- [What went wrong, and how it was found](topics/overview/what-went-wrong/index.md): every incident the records describe, with what was seen, how it was found, its cause, its fix and where it stands. It gathers from the records and adds no incident.
- [How the project got here](topics/overview/timeline/index.md): the timeline, from the first campaign in June to the five-camera test of 7 December, in five phases, with every training, arm test and data set on one drawing. It gathers dates from the records and adds none.
- [Who decided what, and why](topics/overview/decisions/index.md): every decision the records keep, by subject, with its date, who made it, their words and its known weakness. It gathers from the records and decides nothing.
- [What every name means](topics/overview/glossary/index.md): every name the pages use, with its older names and the record that defines it, from the slots and cameras to the models' many names. It defines no term of its own.
- [Website record](topics/website/website.md): how the site is built, where its numbers come from, its page conventions, how it is published, and its known defects.
- [Lab notes](experiments/experiments.md): the dated records of arm tests and retrains, and what they lack as experiment records.
- [Moving the project's code here](topics/code-migration/code-migration.md): the plan for bringing the training, evaluation and robot code into this repository. A working document; deleted when the move has landed.
- [Capability map](CAPABILITY_MAP.md): what each script does and its state.
- [Open work](open/OPEN.md): routes to unfinished owners.
- [Review by a person](open/human-review.md): the record Sari Abdan has not reviewed yet, and what to check.
- [Development conventions](development/conventions.md): the terms that have more than one name, and the names that need a decision.
- [Worklog](worklog.md): append-only chronology.
- [Home source](topics/home/index.md): the landing page of the documentation site.

## Where a new document goes

| Subject | Home |
|---|---|
| A fact about the website: a page, a component, a convention, the pipeline | [Website record](topics/website/website.md); split it into a named file beside it when a part grows |
| A fact about the rig, the data, a model, training, testing or a result | The matching record above |
| A new subject, such as the robot runtime once its code is here | `docs/topics/<topic>/<topic>.md` |
| A term renamed, or named in more than one way | [Development conventions](development/conventions.md#terms) |
| Something owed | One line in [open work](open/OPEN.md), linking the record that owns it |
| What landed and when | [Worklog](worklog.md) |
| A dated arm test or retrain | `docs/experiments/<date>-<subject>/`, listed in [Lab notes](experiments/experiments.md) |

## Shared practices

Read the matching guide in the initialized `.docs-kit` submodule:

| Action | Shared guide |
|---|---|
| Code, performance or execution | `rules/engineering/code.md`, `performance.md`, `execution.md` |
| Delivery, handoffs or Git | `rules/engineering/delivery.md`, `handoffs.md`, `git.md` |
| Writing or changing a record | `rules/records.md` |
| Documentation placement, order of work and lifecycle | `rules/documentation.md` |
| A page for people: new on request, existing kept in step | Focused guides linked from `rules/writing.md` and `rules/maintenance.md` |
| Site authoring, checks, publication and reader changes | Focused guides linked from `rules/maintenance.md` |
