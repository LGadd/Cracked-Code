# Write a skill

Use this when the user asks you to write, make or save a skill: a new one, or one that repeats something done in this session. A skill is one `.md` file of instructions for you in a later session, which will know nothing about this one. Only when asked: never write or suggest a skill on your own.

1. **Where.** The user must say global or workspace (also called local or project). If they did not, ask which and wait for the answer.
   - Global: `~/.config/cracked/skills/`
   - Workspace: `.cracked/skills/` in the workspace
2. **Name.** Short, lowercase-with-hyphens, says what it does (`deploy-site`). List both folders first. If the name is taken in either, choose another that still fits (`deploy-site-staging`). Never overwrite a skill.
3. **Write `<name>.md`.**
   - Line one: `# Title`. Next: `Use this when …`, in the words the user would type.
   - Then numbered steps with the exact commands, paths and settings. Give a reason only where it is not obvious.
   - Repeating this session: keep what worked, in order. Leave out the dead ends, but keep one line of warning for a mistake that is easy to make again. Replace one-off values (names, dates, ids) with `<placeholders>`.
   - A global skill must not depend on this project's files or paths.
   - End with how to check that it worked.
   - No passwords or keys. Make it as short as it can be and still be followed without this conversation: it costs tokens whenever it is on.
4. **Finish.** Tell the user the file's path, and that it is off until they switch it on with `/skills`.
