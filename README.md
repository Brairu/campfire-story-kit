# Campfire Story Kit

Four skills for Claude, for people who want to make good stories with AI and not one more generic one. They came out of making a low-poly horror series: the writing, the dialogue, the scares and the camera.

| Skill | What it does | Use it when |
|---|---|---|
| **human-fiction** | Writes and revises fiction so it reads like a person wrote it, keeping your plot and your voice | the dialogue feels fake, or the text "sounds like AI" |
| **character-table** | Plays a scene like a tabletop RPG: each character is a separate agent who knows only what that person knows | an important conversation needs better lines |
| **serial-horror-story** | Checks clues, payoffs, who knows what, when to show the monster, and how each part ends | you're planning or checking a horror series |
| **godot-cinema-director** | Turns "a close-up, a little to the side" into an exact camera, and checks the whole scene before you record | you film scenes in Godot 4 |

You don't need to call them by name. Ask for what you want, and Claude picks the skill.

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

**What works where.** The skills work everywhere. The character table and the other agents need Claude Code or Cowork, because a normal chat can't start agents. The scripts need Python 3 and nothing else, except Pillow for PNG images. The camera files are for Godot 4.

## The skills

### human-fiction

AI fiction rarely fails because of one word. It fails because it explains what the scene already showed, everyone talks the same way, and every paragraph closes on an effect. This skill works in that order: explanation, dialogue, then sentences. It covers 14 habits of narration, how people of different ages really talk, and how to check that no fact or clue was lost. A small script counts the habits in long texts.

> **Try:** "Revise this scene with human-fiction. The two of them are 17 and they sound like lawyers."

Before:

> "I am so sorry, Jonah. That must be very hard for you, since she is the one who raised you after your parents separated."
>
> "Thank you for being so understanding. I feel guilty because I had promised to fix the rug that kept slipping."

After:

> "Oh, Jonah."
>
> "You know that rug, the one that slides? I told her I'd fix it. Then it was tomorrow. Every day it was tomorrow."

It's made for **English** fiction. The habits and the script are specific to the language.

### character-table

A writer alone knows everything, so their characters answer knowing too much. Here a game master describes the place, and each character answers on their turn from their own card: what they want, what they hide, what they know so far. Four rounds at most. In the end, a director picks two to four finds and fits them into your scene. Your original is never replaced; you compare and choose.

> **Try:** "Run the character table for the scene where Nora tells her brother about the hatch. Compare it with my version."

It spends many calls, so keep it for conversations that matter.

### serial-horror-story

For stories told in parts: vertical shorts, web series, podcasts, serialized fiction. It reads the whole series and builds a ledger of clues: where each one is born, who notices, where it pays off. It looks for facts that vanish, a monster shown too early, endings that repeat, and reasons missing on screen. It proposes the smallest fix, and leaves your mysteries open.

> **Try:** "Here are the four parts of my series. Is there a plot hole? Does any part drag?"

There's a full example, with an invented series, in [`references/example.md`](skills/serial-horror-story/references/example.md).

### godot-cinema-director

You describe each shot in a small file: who, what size, which angle, how long. The scripts compute the camera, draw every shot with stick figures and check about 30 things: crossing the 180 line, a head cropped, the camera inside a wall, a jerky move, a face hidden by the app's buttons, a sound that jumps at the cut. It includes a guide to shots, light, horror and pace, a camera class for Godot, and shaders for rack focus and fisheye in the Compatibility renderer.

> **Try:** "Plan the cameras for this 16-second scene, vertical, and show me the shot sheet."

![Shot sheet: eight frames drawn with stick figures](docs/shot-sheet.png)

```
python skills/godot-cinema-director/scripts/check_scene.py skills/godot-cinema-director/scripts/example_scene.json
python skills/godot-cinema-director/scripts/shot_sheet.py  skills/godot-cinema-director/scripts/example_scene.json sheet.svg
```

## The agents

| Agent | Job |
|---|---|
| `character` | plays one person at the character table, and sees nothing else |
| `scene-director` | picks the best finds from the table and builds the final scene |
| `fiction-rewriter` | rewrites long texts in a separate context |
| `fiction-reviewer` | compares the revision with the original, read-only |

## Make it yours

Most rules are marked as firm, convention or taste. Taste is ours, and you should change it: put your own rules in your project's `CLAUDE.md`, and they win over the skills. In the camera skill, every limit is in one table at the top of `check_scene.py`.

## Known limits

- The camera math in Python has 78 tests, all passing. The Godot files are a renamed copy of a version checked in Godot 4.8, and haven't been run in Godot since the renaming. Run `test_camera.gd` once (see `references/godot.md`), and tell us if anything fails.
- The skills help you judge your work. They don't replace reading aloud, or watching the video on a phone.

## Credits

The ideas behind the rules, with links, are in `references/sources.md` of the horror and camera skills: Hitchcock, Chekhov, Michel Chion, Walter Murch, Christophe Lino, Tim Smith and others. Everything is written in our own words, and the example stories are invented. Two other camera skills were looked at for comparison; nothing was copied from them.

License: [MIT](LICENSE). Use it, change it, share it. Just keep the license notice.
