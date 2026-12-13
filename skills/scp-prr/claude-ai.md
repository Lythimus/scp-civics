### scp-prr on claude.ai

- **Requester details stay on the user's computer.** `$SCP_CIVICS_PROFILE` isn't set here. Don't ask for a name, home address, phone or email in the chat, and don't take them from memory. Draft everything else and put this block where the requester details go:

  `[REQUESTER: complete on the user's computer from the private profile]`

  Head the draft **DRAFT ONLY. NOT SENT. NOT READY TO SEND: requester block incomplete.** Tell the user to finish it in Claude Code with this skill: it fills the block from the profile, restores the header and runs the checklist again.
- **The parish form is filled on the user's computer.** Skip Step 6. Give the field values from `references/portal-form.md` as a list the user can paste, or offer to hand the filling to Claude Code on their computer.
- **No project folder carries over.** A new chat starts with no files. For `--after`, ask the user to attach the draft or sent request, `prr-log.md` and the replies or production, and return the updated log and any follow-up draft as files for them to save.
