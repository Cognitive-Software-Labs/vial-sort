+++
title = "From a typed command to arm motion"
brand_sub = "the path · where it runs · one step · the command and the end · left open"
description = "How a command typed at the robot reaches the arm, for each model family: the menu, the launcher, the session, the policy, which process runs where, and what a session leaves behind."
page_only = "explains the architecture record (docs/topics/architecture/architecture.md), from a typed command to arm motion; it adds nothing to the record"
components = ["toc", "nav", "filelinks", "vs-explore"]
page_css = ["build-sheet.css", "../site/assets/structure.css", "../site/assets/vs-figures.css"]
toc = [["Overview", "#overview"], ["The path", "#the-path"], ["Where it runs", "#where-it-runs"], ["One step", "#one-step"], ["Command and end", "#the-command-and-the-end"], ["Left open", "#what-is-left-open"]]
+++

# From a typed command to arm motion

<section class="card" id="overview">

<p class="opening-kind"><span class="opening-label">Architecture · explanation</span><span class="opening-scope">Explains its record; adds no rule or result</span></p>

## From a typed command to arm motion <span class="opening-sub">— the path a rollout takes through the code</span>

<p class="bs-lead">You start a menu, pick a checkpoint, and type a move such as <code>/go R3 L1</code>. The menu starts one launcher per model family; the launcher checks the devices and opens a logged session; the session turns the move into the training sentence and asks the policy for actions; the arm gets one action a tick. All of it runs on the workstation.</p>

<p class="opening-records">Explains the <a href="architecture-record.html">architecture record</a>, section <a href="architecture-record.html#from-a-typed-command-to-arm-motion">from a typed command to arm motion</a>; adds nothing to it. The record was written from the code at commit <code>190d318</code>; nothing was run for it.</p>

<ol class="opening-plan" start="2" aria-label="Chapters of this page">
<li><a href="#the-path">The path</a></li>
<li><a href="#where-it-runs">Where it runs</a></li>
<li><a href="#one-step">One step</a></li>
<li><a href="#the-command-and-the-end">Command and end</a></li>
<li><a href="#what-is-left-open">Left open</a></li>
</ol>

</section>

<section class="card" id="the-path">

## A command reaches the arm through a menu, one launcher per family and one logged session

<p class="bs-lead">The menu lists the runs that have a checkpoint and starts the launcher of the picked one's family; the launcher finds the arm and cameras and drives the arm home; the session reads what you type and asks the policy for actions.</p>

<!-- include: fragments/system/command-to-motion/path.html -->

<a href="#fig-path">Figure 1</a> is the whole path. Pick a model family and its launcher, its policy and its links light up. The three families share the menu, the devices, the session and the arm. They differ in the launcher and in where the policy runs. π0.5 and FLUX 3 Action run on the GPU inside the session's process. Isaac 0.5 cannot: it needs Perceptron's own LeRobot, so the session runs a stand-in that asks a second process for actions ([the path, stage by stage](architecture-record.html#the-path-stage-by-stage)).

<div class="scroll" role="region" aria-label="The path from a typed command to arm motion, stage by stage" tabindex="0" data-reader-horizontal>

| Stage | File | Hands on |
|---|---|---|
| Menu | `lab/rollout/rollout.sh`, `rollout_menu.py` | `RUN_DIR=<run> bash <launcher> <step>` |
| Launcher | `lab/rollout/pi05.sh`, `isaac.sh`, `flux.sh` | the session's arguments |
| Devices, home pose | `lab/rig/ws_devices.sh`, `home_arm.py` | the arm's port, the cameras, the arm at home |
| Session | `lab/rollout/rollout_logged.py` | the checked task, and a session log |
| Policy | the checkpoint, or for Isaac 0.5 `isaac_remote` and `isaac_server.py` | a chunk of joint targets |

</div>

<!-- include: fragments/system/command-to-motion/checks.html -->

<a href="#fig-checks">Figure 2</a> shows what happens before the arm moves. A launcher stops at the first check that fails. Only Isaac 0.5 checks that the weights are in the checkpoint's `hf_model/` and that at least 70,000 MiB of the GPU are free. Then the model loads once, and the arm waits for `/start` or `/go` ([before the arm moves](architecture-record.html#before-the-arm-moves)). The menu also warns and asks when a training is on the GPU: rollouts and training must not overlap.

</section>

<section class="card" id="where-it-runs">

## Everything runs on the workstation; Isaac 0.5 adds a second process, not a second machine

<p class="bs-lead">The arm, the cameras, the GPU and the session are all on the workstation, so nothing the policy reads or sends crosses the network while the arm moves. Isaac 0.5's server is a second process there, reached over a Unix-domain socket.</p>

<!-- include: fragments/system/command-to-motion/machines.html -->

<a href="#fig-machines">Figure 3</a> puts each part on its machine. The session process reads the cameras over USB, sends joint targets to the arm over its serial port, and writes the recording and the session log into the data folder `~/lerobot`. After `/stop`, the π0.5 and Isaac 0.5 launchers upload the recording. Pick FLUX 3 Action and the upload stays dark: its launcher has no upload step ([the machines](architecture-record.html#the-machines)).

<!-- include: fragments/system/command-to-motion/isaac-hop.html -->

<a href="#fig-isaac-hop">Figure 4</a> follows the stand-in and the server of an Isaac 0.5 session. The stand-in starts the server with the Isaac environment's Python, waits up to 900 s for it to load, and then asks for a chunk each time its queue is empty. The server answers with a 60 × 6 chunk in degrees. It converts the joints to Isaac's convention on the way in and back on the way out. No network port is opened: the socket is a file in a temporary folder, with a random key ([the Isaac server](architecture-record.html#the-isaac-server-a-second-process-not-a-second-machine)).

</section>

<section class="card" id="one-step">

## Each tick sends one action; the policy predicts again only when its queue is empty

<p class="bs-lead">At 30 ticks a second the session reads the cameras and the joints and sends one action. A policy predicts a chunk of actions at once and runs only its first part: 15 of 50 for π0.5, 30 of 60 for Isaac 0.5, 32 for FLUX 3 Action.</p>

<!-- include: fragments/system/command-to-motion/chunks.html -->

<a href="#fig-chunks">Figure 5</a> draws the chunks on one axis of actions sent. π0.5 predicts again every 15 actions, half a second; Isaac 0.5 every 30, one second; FLUX 3 Action every 32, a little over one. In sync mode the arm waits at each new chunk. Only π0.5 has real-time chunking, which computes the next chunk while the arm moves. The waits in the scripts' comments, about 0.3 s, 0.5 s and 1.3 s, are what their author wrote, not measurements; the rates measured on the arm are in the [evaluation record](evaluation-record.html#execution-modes-and-replanning).

<div class="scroll" role="region" aria-label="Each model family's settings on the arm" tabindex="0" data-reader-horizontal>

| | π0.5 | Isaac 0.5 | FLUX 3 Action |
|---|---|---|---|
| Actions in a chunk | 50 | 60 | 42, the checkpoint's own; the launcher does not set it |
| Sent before the next chunk | 15 | 30 | 32 |
| Seconds per take | 60 | 60 | 60; the menu passes 90 |
| Real-time chunking | `--rtc` | refused | no flag |

</div>

<!-- include: fragments/system/command-to-motion/cameras.html -->

<a href="#fig-cameras">Figure 6</a> shows which cameras each policy reads. Every camera is opened at 640 × 480, 30 frames a second. π0.5 reads all five under their own names. Isaac 0.5 reads `wrist` as its slot `top` and `top_down` as `side`; its five-camera fine-tune reads the other three under their own names. FLUX 3 Action reads one scene camera, renamed `scene`, and `wrist`. The launcher asks only for the cameras the checkpoint reads ([each family's settings](architecture-record.html#each-familys-settings)).

</section>

<section class="card" id="the-command-and-the-end">

## A typed line is checked before the policy reads it, and `/stop` leaves a recording and a log

<p class="bs-lead">The session logger reads every line first: slot codes become the training sentence, a free text is replaced by it or not sent, and a note goes to the log. At <code>/stop</code> the arm goes home and the recording and the log stay in the data folder.</p>

<!-- include: fragments/system/command-to-motion/typed.html -->

<a href="#fig-typed">Figure 7</a> follows a typed line. `/go R3 L1` becomes "Move the vial from position 3 of the right rack to slot 1 of the left rack." and starts a take. A `/subtask` text is read for a move; the training sentence replaces it, or nothing is sent. `/raw` sends the text unchecked. A note, or any line without `/`, goes only to `events.jsonl`. The task reaches LeRobot as `/subtask`, so the model is not reloaded ([how the typed command reaches the policy](architecture-record.html#how-the-typed-command-reaches-the-policy)).

<div class="scroll" role="region" aria-label="What each typed command does" tabindex="0" data-reader-horizontal>

| Typed | Does |
|---|---|
| `/go R3 L1` | set the move, then start a take |
| `/t R3 L1` | set the move only |
| `/note <text>` | note the last take |
| `/reset` | stop the take, arm back home |
| `/stop` | end the session |

</div>

<!-- include: fragments/system/command-to-motion/saved.html -->

<a href="#fig-saved">Figure 8</a> shows what a session leaves. The recording is a LeRobot dataset, one episode per take; the session log holds `session.json`, `events.jsonl` and the logs. π0.5 and Isaac 0.5 upload the recording to a public Hugging Face dataset after `/stop`, never during the session. `flux.sh` never calls the upload: a problem found in the code, drawn in red. The scorer, `assess_rollouts.py`, reads the logs with the recordings ([how a rollout stops](architecture-record.html#how-a-rollout-stops-and-what-is-saved)).

</section>

<section class="card" id="what-is-left-open">

## What is left open

<p class="bs-lead">The record describes the code, not a run of it. LeRobot's own loop is outside this repository, and the code has a few gaps and stale comments the record lists.</p>

<div class="bs-checks open-points">
<div class="bs-check"><span class="bs-badge bs-off">Not verified</span><h3>LeRobot's own loop</h3><p>The action queue, the wait in sync mode and the background thread of real-time chunking for π0.5 and FLUX 3 Action are in the <code>lerebot</code> fork, not here; FLUX 3 Action's 32 is only a comment.</p></div>
<div class="bs-check"><span class="bs-badge bs-bad">Found in the code</span><h3>FLUX 3 Action has no upload step</h3><p><code>flux.sh</code> ends with <code>exec</code> and never calls the upload after <code>/stop</code>, though the lab guide says the launchers upload then. Whether LeRobot pushes a FLUX recording in the background during a session is not verified.</p></div>
<div class="bs-check"><span class="bs-badge bs-wait">Stale</span><h3>Old paths in comments</h3><p>Several Isaac 0.5 comments and messages still name <code>tools/isaac/…</code> paths, and <code>isaac.sh</code> still says its checkpoint reads two cameras.</p></div>
</div>

The full list is in the record's [known problems](architecture-record.html#known-problems) and [not verified](architecture-record.html#not-verified). [The code](the-code.html) shows where these files sit among the rest, and [how to](how-to.html) gives the commands to run a rollout.

</section>
