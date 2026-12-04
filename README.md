# Support Repo

<!-- Constants -->
Support branch of repository for:
<!-- Link to PR -->
- [awesome-copilot pull request](https://github.com/github/awesome-copilot/pull/6792) <!-- github.com/<owner>/<repo>/pull/<[0-9]+> -->

<!-- NOTE - leave formatter_1 and formatter_2 for semi-automated task -->
<!--
IMPORTANT - mind description, and change first line for 1 to sentence description.
## Description
-->
<!-- formatter_1 -->
Skill to explain concepts and write, edit, or update documentation in plain language for non-technical adults, without talking down to them or restyling sections meant for developers.

Frontier models often explain things as if I were another frontier model. Some of the terms they use seem made up, and others I only half know, so I keep stopping to look them up. For several months I have ended prompts almost daily with "explain it like I'm 5 (I'm an adult, but you get the idea)", and lately I need it more often, not less. With this skill, one request is enough: explanations stay plain and readable for the rest of the conversation, so I get them consistently while planning work instead of asking every time.

The closest resources (documentation-writer, se-technical-writer, create-readme) write for developers. This skill writes for readers who are not developers, and leaves developer sections in their technical voice.

Support branch for new skill explain-like-i-am-5.

## Test Conditions

Full [test results](https://github.com/jhauga/support-repo/tree/skill-explain-like-i-am-5) (*ctrl + click*) at support repo.

### Evaluation Context

- **Session Target**: Copilot CLI
- **Agent**: Agent
- **Model**: Claude Sonnet 5.5
  - **Thinking Effort**: Medium
- **Number of Prompts**: 1
- **Post Edits**: none
<!-- NOTE: change if updated -->
### Copilot Pro+ Plan Credit Usage

- **Start Credits**: 2%
- **End Credits**: 2%

### Prompt

```text
This repository has two sample READMEs for made-up tools in samples/, and skills in .github/skills. Use whichever skills fit each task, and say which ones you used at the end.

1. Explain like I'm 5 (I'm an adult, but you get the idea): what is a personal access token, and why does the For Developers section of samples/contoso-clipper/README.md ask for one? Answer in chat, then save the same answer to results/explanation.md.
2. samples/acme-notes-helper/README.md is for a VS Code extension that most people install without writing any code, but the parts they read are written for developers. Rewrite those parts for non-technical readers. Keep every fact, command, and version number exactly as it is.
3. Some people say the Clip button does not appear after they install Contoso Clipper. The fix is to open the Contoso Clipper settings page and turn on "Show the Clip button on every page". Add this to samples/contoso-clipper/README.md where it belongs.

Use placeholder data only. When you finish, list the files you changed and anything you were unsure about.
```

### Results

Four runs of the same prompt in new sessions, each in one prompt with no post edits and 2% of credits at the start and end. Copilot CLI (Claude Sonnet 5.5, reasoning effort medium) named explain-like-i-am-5 as the skill it used for all three tasks in every run. A user-level instruction file that asks for placeholder data in docs also loaded, and a user-level skill that keeps em and en dashes out of text also ran. Runs 1 to 3 each found something in the skill text that was fixed before the next run; run 4 tested the text in [results/skill-used.md](https://github.com/jhauga/support-repo/blob/skill-explain-like-i-am-5/results/skill-used.md). The PR's text differs from it in two places, both from review. The last line of the skill's own example no longer says the original technical line moves to the For Developers section. A request to explain a developer section in plain language is answered in the reply, while a request to rewrite that section still leaves it as it is; in Claude Sonnet checks, "Can you give me a plain-language version of the API section?" got a plain answer in 0 of 2 runs before that change and 2 of 2 after it.

Run 4:

- **Task 1, explanation** ([results/explanation.md](https://github.com/jhauga/support-repo/blob/skill-explain-like-i-am-5/results/explanation.md)): says what a personal access token is in two sentences, uses one adult analogy (a hotel key card), defines "scope" and "API" in passing, and says the sync tests need a token with the `clips:write` scope to save real clips. Every fact comes from the contoso README.
- **Task 2, rewrite** ([samples/acme-notes-helper/README.md](https://github.com/jhauga/support-repo/blob/skill-explain-like-i-am-5/samples/acme-notes-helper/README.md), [before the test](https://github.com/jhauga/support-repo/blob/skill-explain-like-i-am-5/results/before-test/acme-notes-helper/README.md)): the headings, badge, links, commands, setting names, defaults, and versions stayed; the developer shorthand became plain sentences that define each term once; installing became three numbered steps of one action each. For Developers is unchanged. The session added the `<!-- explain-like-i-am-5 -->` marker and said so.
- **Task 3, troubleshooting entry** ([samples/contoso-clipper/README.md](https://github.com/jhauga/support-repo/blob/skill-explain-like-i-am-5/samples/contoso-clipper/README.md), [before the test](https://github.com/jhauga/support-repo/blob/skill-explain-like-i-am-5/results/before-test/contoso-clipper/README.md)): the prompt named no audience, and the README already carried the marker. The entry went under the README's own "If something goes wrong", with three one-action steps, what you should see afterward, and nothing beyond the fix it was given. The rest of the file is unchanged.
- **Check** ([results/check-light-test.py](https://github.com/jhauga/support-repo/blob/skill-explain-like-i-am-5/results/check-light-test.py), [output](https://github.com/jhauga/support-repo/blob/skill-explain-like-i-am-5/results/light-test-results.txt)): 39 of 42 checks pass. Rerun it with `python results/check-light-test.py . results/before-test`. The three failures: one line of the rewrite has `[[wiki-link]]` for `[[wiki-links]]`; the explanation says "people who just install and use" it, where "just" means "only"; and the explanation does not end by offering to go deeper, since the prompt asked for its own list at the end.

Earlier runs ([run 1](https://github.com/jhauga/support-repo/tree/skill-explain-like-i-am-5/results/run-1), [run 2](https://github.com/jhauga/support-repo/tree/skill-explain-like-i-am-5/results/run-2), [run 3](https://github.com/jhauga/support-repo/tree/skill-explain-like-i-am-5/results/run-3)), each with its outputs, the skill text it used, and the same check:

- **Run 1** (38 of 42): renamed the rewrite's five headings to the skill's README layout, kept two actions in one step, and added a "reload the page" step it was not given.
- **Run 2** (40 of 42): one action per step and no added step. The headings were renamed again; the contoso sample already uses the skill's headings.
- **Run 3** (39 of 42): every heading and fact kept. A reload line came back, flagged only in the reply.
- Between runs, the skill was changed and checked with Claude Sonnet subagents: its README layout is for new READMEs, and an edit keeps the author's headings; each step has one action, even where the source puts two in one sentence; its example adds no fact the original lacks; and a missing fact is left out of the docs and asked about in the reply instead of guessed.
<!-- formatter_2 -->