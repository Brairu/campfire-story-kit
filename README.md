# Campfire Story Kit

Skills for AI coding agents, such as Claude Code, OpenCode, Codex and Gemini CLI, for people who want to write good stories with AI and not one more generic one. Any genre, any size: a page, a script, a series, a book.

**New to this?** Say: *"I want to write a story and I don't know where to begin."* Stuck in the middle of one? Say that.

| Skill | What it does | Use it when |
|---|---|---|
| **start-a-story** | Takes you from no idea, half an idea or a draft that stopped to a finished story | you don't know where to begin, or you keep starting again |
| **story-structure** | Finds holes, loose clues, scenes that change nothing and weak endings, in any genre | you're planning a story, or something in it doesn't work |
| **human-fiction** | Writes and revises fiction so it reads like a person wrote it, keeping your plot and your voice | the dialogue feels fake, or the text "sounds like AI" |
| **horror-story** | When to show the monster, how a scare works, silence and dread | the story, or one scene, should frighten |

You don't need to call them by name, and you don't need all of them. Ask for what you want, and the AI picks the skill. They work together: structure decides what happens, human-fiction decides how it's said.

## Install

### In the Claude app (claude.ai or desktop)

1. Open **Customize > Plugins > Add**.
2. Choose **Add marketplace > Add from a repository** and type `Brairu/campfire-story-kit`.

Or download the zip and choose **Add > Upload plugin**.

### In Claude Code

```
claude plugin marketplace add Brairu/campfire-story-kit
claude plugin install campfire-story-kit@campfire-story-kit
```

To try it from a folder or a zip without installing: `claude --plugin-dir ./campfire-story-kit.zip`

### In OpenCode, Codex, Gemini CLI, Qwen Code, Antigravity, Copilot CLI or Cursor

```
git clone https://github.com/Brairu/campfire-story-kit
python campfire-story-kit/install.py opencode
```

Change `opencode` to `codex`, `gemini`, `qwen`, `antigravity`, `copilot` or `cursor`. Add `--project path/to/folder` to install in one project only, and `--dry-run` to see what it would do. It never overwrites a file of yours unless you say `--replace`, which is also how you update.

No Python? Copy the folders inside `skills` to `.agents/skills`, in your project or in your home folder. All of these programs read it, and so do many others. That way you get no agents.

### Which programs, and how sure we are

| Program | Skills | Agents | How we know |
|---|---|---|---|
| Claude Code | yes | yes | made and used in it |
| OpenCode 1.19, Codex 0.180, Gemini CLI 0.74, Qwen Code 0.32 | yes | yes | installed and run in December 2026, with a stand-in for the AI: the program found the skills, called an agent, and gave it the right model and an empty context |
| Antigravity, Copilot CLI, Cursor (now Grok Build) | should | should | follows their documentation, not tried yet |
| Others that read `.agents/skills` | should | no | use `install.py other` |
| A plain chat, such as the ChatGPT or DeepSeek site | by hand | no | paste the text of a `SKILL.md` at the start of the chat |

If you try one of the "should", tell us in an issue.

### With any model

DeepSeek, GLM, Kimi, Llama and Qwen are models, not programs: you choose them inside one of the programs above, or run them on your own computer. Nothing here asks for a model by name. Agents use the model of your session unless you say otherwise:

```
python campfire-story-kit/install.py opencode --model deepseek/deepseek-flash
python campfire-story-kit/install.py opencode --model fiction-reviewer=openai/gpt-5.4
```

The name is the one your program uses. In Gemini CLI, for example, it has no provider in front, and Antigravity only takes `flash` or `pro`. The skills were written and compared on Claude. Other models haven't been judged yet, and a small one may follow fewer of the rules.

The two agents are a help for long texts, not a need: without them, the skills do the same work in your session. One small script needs Python 3, and nothing else.

## The skills

### start-a-story

Five steps: seed, bible, scenes, draft, finish. It begins where you are, asks little, and gives you something in the first answer. Two one-page templates with a filled example are in [`templates`](skills/start-a-story/templates). If you stopped halfway, it doesn't send you back to the beginning.

> **Try:** "I have three chapters and I keep rewriting the first. No homework, please."

### story-structure

It reads the whole story and keeps a ledger of promises: where each clue is born, who notices, where it pays off. For longer stories it makes six passes, one thing at a time: the calendar, the body, the things, who knows what, who disappears, what was left unanswered. It proposes the smallest fix, looks for the mistake that could be a gift, and leaves your mysteries open.

> **Try:** "Here's my outline. Is there a hole? Does any part drag?"

An example of a hole and one fix that closes two:

> Ruth is afraid of water (3) and rows alone at night (6), and Sam somehow knows about the boat (5). What if Sam taught her, in secret, between those chapters? Then both are true, and when he denies having seen her, he's lying for her.

Two full examples, a one-minute comedy and a three-part mystery, are in [`references/examples.md`](skills/story-structure/references/examples.md).

### human-fiction

AI fiction rarely fails because of one word. It fails because it explains what the scene already showed, everyone talks the same way, and every paragraph closes on an effect. This skill works in that order: explanation, dialogue, then sentences. It covers 14 habits of narration, how people of different ages really talk, who in a conversation knows more than they say, and how to check that no fact or clue was lost.

> **Try:** "Revise this scene. The two of them are 17 and they sound like lawyers."

Before:

> "I am so sorry, Jonah. That must be very hard for you, since she is the one who raised you after your parents separated."
>
> "Thank you for being so understanding. I feel guilty because I had promised to fix the rug that kept slipping."

After:

> "Oh, Jonah."
>
> "You know that rug, the one that slides? I told her I'd fix it. Then it was tomorrow. Every day it was tomorrow."

It's made for **English** fiction. The habits and the script are specific to the language.

### horror-story

Only what is about fear: a ladder from the first noise to the body of the monster, five steps of a scare that works, why people walk toward the danger, and what silence is for. With separate pages for [very short horror](skills/horror-story/references/very-short.md) and for [hard cases](skills/horror-story/references/hard-cases.md): horror for children, horror that is also funny, horror with no monster.

> **Try:** "My creature shows up in the second scene and nobody is scared. Why?"

## The agents

| Agent | Job |
|---|---|
| `fiction-rewriter` | rewrites long texts in a separate context |
| `fiction-reviewer` | compares the revision with the original, read-only |

## Make it yours

Most rules are marked as firm, convention or taste. Taste is ours, and you should change it: put your own rules in your project's instructions file (`AGENTS.md`, `CLAUDE.md` or `GEMINI.md`, depending on the program), and they win over the skills. Beliefs, humor, how sad an ending may be: the skills ask you once, and your answer beats their advice.

## Known limits

**A strong model already writes well without this.** We compared answers with and without these skills on invented cases, with a reader who didn't know which was which. In the first two blind rounds the skills won only one case in four each time: the rules made the text careful and a little dull. We changed them so they check a first version instead of dictating it, and in the last round they won three in four, two of them by a small margin. One reader, twelve cases: judge with your own text.

In all three dialogue cases, the version made with the skills kept more of the original facts.

They help you judge your work. They don't replace reading aloud, or one honest reader.

## Credits

The ideas behind the rules, with links, are in the `references/sources.md` of each skill that has one: Hitchcock, Chekhov, Michel Chion and others. Everything is written in our own words, and the example stories are invented.

License: [MIT](LICENSE). Use it, change it, share it. Just keep the license notice.
