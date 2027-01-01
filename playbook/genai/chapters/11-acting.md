# Coding and computer agents
part: Building agents
blurb: The two most developed kinds of agent, and what they teach about all the others.

## Why coding agents work so well

Code gives instant, honest feedback. It runs or it does not. Undo is free with git. And everything is text. If you want an agent to succeed somewhere else, **copy those conditions**: fast checks, easy undo, readable state.

```dia
a 0 0 Understand|search, read
b 1 0 Reproduce|a failing test
c 2 0 *Change|small edit
d 3 0 Run tests
e 4 0 Show diff|to a person
a > b
b > c
c > d
d > e
d >> c : still failing
```
caption: The failing test at step two is what makes the rest reliable.

Progress has been quick. When SWE-bench appeared in 2023, with 2,294 real GitHub issues, the best model solved **1.96%**. SWE-agent reached 12.5% in 2024 with a better interface. Anthropic's evals article says leading scores on the easier "Verified" set rose from 40% to over 80% in a year. Popular tests also leak into training data, so **your own repository is the only test that counts**.

## Working well with one

- **AGENTS.md**: how to build and test, the style, what never to touch. Short, and correct.
- Ask for a plan first, then the change.
- Small pieces. Commit each one.
- Give it the means to check: tests, linters, a running app, screenshots.
- **Read the diff.** You own what you merge. Watch for deleted tests, caught-and-ignored errors, and made-up functions.

## Computer use

The agent sees a screenshot, then clicks and types. It works where there is no API.

On OSWorld, people completed over 72% of 369 tasks, while the best model in the 2024 paper managed 12%. On WebArena it was 78% for people against 14%. Current models do far better, but the reasons for failure are the same: finding the exact place to click, long tasks, pop-ups, and slow pages.

| Option | Speed | Breaks when |
|---|---|---|
| An API | Fast | Rarely |
| Page structure (the accessibility tree) | Medium | The layout changes |
| Screenshots and clicks | Slow | Anything moves |

Choose the highest row you can.

**Practical**: wait for the page to settle before acting; check after each step that it worked; use keyboard shortcuts; keep a saved login in a separate profile with few rights.

> [!trap] The web can talk to your agent
> Anything on the screen is input. An advert can contain instructions. A browsing agent logged in to your email is the riskiest design there is. Use a separate browser with no saved logins, a list of allowed sites, and a person for payments and passwords.

## Sandboxes

Assume generated code is hostile. Give it a throwaway machine with no secrets, no network except a short list, limits on memory and time, and nothing that matters mounted. Plain containers share the host's kernel, so for untrusted code use stronger walls such as gVisor or micro-VMs.

> [!say] "Would you let an agent merge its own pull requests?"
> For a narrow class, such as dependency bumps or formatting, with strong tests, an automatic rollback and a daily limit. Otherwise a person reviews. I'd look at how often its changes are reverted or need fixes afterwards, and widen the class only when that's as good as our human rate.
