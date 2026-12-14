# Review of the documentation by a person

The records were written on 2026-11-28 by AI agents (Claude) from the files in this repository, and checked only by the documentation build and lint, which test links and structure, not facts. The project owner decided the same day that Sari Abdan reviews them. Sari Abdan reviewed eight of the nine on 2026-12-05 and 2026-12-06; the [worklog](../worklog.md) records each review. The one left waits until the code has moved.

Until a record is reviewed, treat it as a careful summary of the repository's files, not as confirmed project knowledge.

## What to review

| Record | What a reviewer who knows the project should check |
|---|---|
| [Moving the code here](../topics/code-migration/code-migration.md) | Whether the breakdown fits the code as it is on the workstation |
| [Architecture](../topics/architecture/architecture.md) | Written from the code on 2026-12-13: whether the path from a typed command to arm motion, the machines and the how-tos match how the rig is really run, and the seven known problems found in the code |
| [Related work](../topics/related-work/related-work.md) | Whether each paper is described fairly and whether the comparison with this project is fair |

## What the review should settle

- Each record's sections "Where sources disagree" and "Not verified": for every row, which source is right, or the missing fact.
- The [known defects](../topics/website/website.md#known-defects), for those that need someone who knows the rig or the sessions.
- Anything a record states that is wrong, missing or misleading. The agents could only read what is in this repository; they had no recordings, logs or code.

## Recording the review

When a record has been read and corrected, add a line to the [worklog](../worklog.md) naming the record, the reviewer and the date, and remove the record from the table above. When the table is empty, this document and its line in [open work](OPEN.md) are deleted.
