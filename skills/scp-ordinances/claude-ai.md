### scp-ordinances on claude.ai

- There is no index here to start with, and none carries into a new chat. Follow "If there is no index", with one change: the user attaches the whole-code PDF to the chat instead of saving it. Build with `--dir` pointing at a working folder, since `$SCP_CIVICS_DATA` isn't set. Say the index lasts only for this chat.
- Municode refuses automated browsers, and code here may not reach it at all. Never fetch the PDF yourself. Without the PDF, use `since` for recent ordinances and say the code search could not be run.
- Duet has no `tesseract`, so a page with ink but no text layer is skipped there. Report the pages the build warns have "ink but no text".
