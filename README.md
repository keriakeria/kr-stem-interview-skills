# Korean STEM Job Interview Skills

Three Claude Code skills for new graduates applying to science and engineering jobs in Korea. They don't write your application for you. They **evaluate your answers and help you practice**.

The skills are written in Korean and made for Korean-language applications and interviews.

| Skill | What it does | Try saying |
|---|---|---|
| `kr-review-panel` | Five simulated reviewers read your cover letter or interview answer, then give a pass, hold or fail verdict with feedback. It doesn't rewrite your text; you choose which feedback to apply. | "이 자소서 심사해줘" (Review this cover letter) |
| `kr-pt-interview` | Gives you made-up defect data, listens to your presentation, then asks follow-up questions and gives feedback. Covers etching, deposition, photolithography, chemistry and batteries. | "식각 PT 면접 연습하자" (Let's practice an etching presentation interview) |
| `kr-major-interview` | Digs into one technical topic, from definition to principle, variables, limits and real-world use, to find where you get stuck. | "ALD 전공 면접 깊게 해줘" (Give me an in-depth technical interview on ALD) |

## Installation

Copy the three folders inside `skills` to `~/.claude/skills/`. On Windows, that is `C:\Users\<username>\.claude\skills\`. Start a new conversation to use them.

The data problems in `kr-pt-interview` need Python 3, with no extra packages. To check that it works, run:

macOS, Linux, Git Bash:

```
python3 ~/.claude/skills/kr-pt-interview/scripts/pt_problem.py selftest
```

Windows PowerShell:

```
py -3 "$HOME/.claude/skills/kr-pt-interview/scripts/pt_problem.py" selftest
```

## Before you use them

- **The verdicts are simulated.** They don't reflect any company's actual criteria or your chances of being hired. The skills deliberately give no scores or pass rates.
- All data in the presentation problems is made up. None of it comes from a real company's past interviews.
- Some of the technical grading criteria come from sources that could not be verified. These are marked in the files, and there may be mistakes.
- The surveys behind the review criteria date from 2014 to 2025. Check the current job posting when you apply.
- Any cover letter you paste is sent to the AI service you use. Remove contact details and other personal information first.
- Some companies penalize or ban cover letters written with AI. Check the rules in the job posting.

These skills were made with Claude.

## License

[MIT](LICENSE)
