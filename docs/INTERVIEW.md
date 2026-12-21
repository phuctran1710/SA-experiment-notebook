# Stakeholder interview - evidence

Owner: Duy. This file is the source for findings F1-F9 in `design/01_problem_brief.md`.

## 1. Session
| Item | Value |
|---|---|
| Stakeholder | The course instructor, acting as an AI researcher |
| Date | 12 December 2026 |
| Length | 6 min 31 s (one audio recording, `Project_B.m4a`) |
| Interviewers | [Duy: names of the members who asked questions] |
| Other input | Points the instructor gave to the whole class (marked *Class* below) |
| Audio | [Duy: where the audio is kept, for example the team drive] |

The handout asks for a 20-minute interview. Ours took 6 min 31 s.
Points that the interview did not settle are written down as team assumptions
(AS-1 to AS-13 in file 01) and as open questions (file 01, section 7, and section 4 below).

## 2. How the transcript was made
- Automatic speech-to-text: Whisper large-v3-turbo, English (run with sherpa-onnx).
  A second model (Whisper small) gave the readings marked `(alt)` where the two differ a lot.
- Speakers are not labelled. Questions from the team and answers from the stakeholder run together.
- Accented speech: some words are wrong, for example "late type" means **LaTeX** and
  "no charge" at [01:47] means nodes with no parent. Check unclear lines against the audio.
- Not edited by hand. Only the second model's reading of [00:41] was left out, because it was unusable.

## 3. Findings and where they come from
| # | What the stakeholder said (transcript) | Time |
|---|---|---|
| F1 | "So we would like to know what field you are working in. AI." / "You do the experiment where you will change in some hyperparameter." / "parameters like alpha, beta, gamma, whatever the program is required" | [02:20]-[02:49] |
| F2 | "One project is one program or one algorithm." / "So the project don't mix." | [01:10], [01:27] |
| F3 | "Each node will have the title, we have the date time, the experimenter's name." / "We have the input parameters, we have the output results, we have the metrics and then additionally we can key in some kind of notes." / notes with LaTeX ("late type") for formulas. Expected outcome: said in class. | [03:19]-[04:03]; *Class* |
| F4 | "can one experiment come from two different experiments? Yes ... we allow flexibility enough to the user to go and join them." / "But you must inherit the parameters of it. But when they inherit, they may be clashed." | [04:18]-[04:52] |
| F5 | "the objective is to store records" / "it's very hard to keep track of which one comes after which one" / "visualization and tracking" | [05:17]-[05:48] |
| F6 | "You can open and then you can replace the other one." / "You just handle one project at a time." | [00:22], [02:20] |
| F7 | "So you can have many trees but mostly one big tree." / "For example, I have one tree, then I have one node, and then one node. ... But you have three trees." | [00:52], [01:47] |
| F8 | "Do you want to store the detailed code file? No, no, no. You just store the file name" / "Sometimes the result is detached from the program ... So we need to attach them to the program." | [03:06], [06:06] |
| F9 | "for one user only single user" | [06:14] |

## 4. What the interview did not settle
| Point | What we did | Where |
|---|---|---|
| How a clash between inherited parameters is settled ([05:06] alt: "we need some way ... to allow the user to check") | The researcher picks one parent's value for each clash | AS-4, UC-03 |
| Extra trees in one project (F7) | The team chose one tree per project; an extra tree goes in its own project | AS-3, rule 7 |
| Limit on the number of parents in a merge | No limit; at least two | File 01, section 7 |
| "Output results" versus "metrics" | `results` holds numbers only; other outputs go in the notes | AS-11 |
| Merging unfinished experiments | Only COMPLETED parents | AS-12 |
| Experimenter's name filled in automatically | No; the field is optional | AS-7 |

## 5. Full transcript (automatic)
```text
[00:00] The first question is, Maximum, how many experiments you work in? One experiment is one project. So by the one experiment, we have many branches. Oh, actually, how many projects you work in at the same time? Oh, I don't know what you mean by one project is one tree. So this one is going to open.
[00:22] They are not simultaneous. You can open and then you can replace the other one. I understand. But like, we will have many trees in one project. And one tree for one project, right? Many tree. No, it's one tree but with many notes.
[00:41] Many trees. But it can be many trees. The knot will have no chance. So you can have that as well.
[00:52] So you can have many trees but mostly one big tree. One big tree and then maybe one or two trees without a charm. So let's say you have many projects, you are working at the same time. So you will have many trees. No, no. No, no, yes.
[01:10] One project, one tree? Mostly one project, one tree. Yes, but like if you have many projects running at the same time? No, different projects. One project is one program or one algorithm. Yes. So you have different algorithm, algorithm A, algorithm B, algorithm B, project A, project B, project C. Okay. Okay.
[01:27] Each branch in the tree is a variation of one project. I understand. So this is one project. So the project don't mix. Yes. But it's possible for one project to have.
[01:47] Nodes that have no charge. So yeah, it's considered as three trees. For example, I have one tree, then I have one node, and then one node. So this is still one for J. But you have three trees. Okay. Okay.
[02:01] So, like... Okay, you can have multiple trees in one project. No, I think our plan is like one project will be one tree and you will have multiple projects. You are working at the same time.
[02:20] So if you click into this project, it will show this tree. That project will be for that tree. Every tree will have... Each project you have to reload. You just handle one project at a time. Okay. So we would like to know what field you are working in. AI. Like technology.
[02:43] You do the experiment where you will change in some hyperparameter.
[02:49] So this hyper parameters has to be manually created. So you can allow the needs of parameters like alpha, beta, gamma, whatever the program is required. So this project...
[03:06] Just help you to track the historical data. Do you want to store the detailed code file? No, no, no. You just store the file name you want to.
[03:19] The fire name? Yeah, the fire name. No code, no code not stored in the door. And the subject that you change for that experiment and maybe the output? There are many things we will come to that. Each node will have the title, we have the date time, the experimenter's name.
[03:37] We have the input parameters, we have the output results, we have the metrics and then additionally we can key in some kind of notes. And the notes we key in maybe we need to have late type we can key in.
        (alt) We have the input parameters, we have the output result, we have the metrics and then we add in some kind of nodes. And the nodes we key in, maybe we need to have late time we can key in.
[03:52] formula. It is certainly for him and his life. So that we can read them the formula.
        (alt) the formula. It's a research in detail. So that we can read the formula.
[04:03] The formula for the equation, the mass change. For the 1.5 change. Some comments you write, you may refer to some formula. Yeah, okay.
[04:18] Let's say, can one experiment come from two different experiments? Yes, I think you can. So we allow flexibility enough to the user to go and join them.
[04:36] So let's say for this layer you have four different experiments. So you must inherit the two biomedical experiments. Yeah, you must experiment into one new experiment. Yeah, I think it should be able to.
[04:52] But you must inherit the parameters of it. But when they inherit, they may be clashed. They may overrun each other or they may not.
[05:06] Okay, okay, thank you.
        (alt) So I think we need some way to make sure that it's possible to allow the user to check if they need or not.
[05:17] What is your expectation of a success project? So the objective is to store records.
[05:35] of the experiments because when you run many experiments, you will miss, if you store them in a single exam, it's very hard to keep track of which one comes after which one. So we have a branching one.
[05:48] So you want visualization? Yeah, visualization and tracking so that we know this time we run this, what is the...
[06:06] Sometimes the result is detached from the program. So we don't know, this result came from this program. So we need to attach them to the program.
[06:14] so the last question is this project this application just only for you or for your team for one user only single user okay thank you
```
