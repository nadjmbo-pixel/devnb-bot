# NB Auto Publisher

Automatically announce new GitHub releases from public repositories owned by `nadjmbo-pixel` in the Telegram channel [@nbmodss](https://t.me/nbmodss).

## What it does

- Checks all public, non-archived, non-fork repositories owned by `nadjmbo-pixel`.
- Checks for the newest GitHub Release every 30 minutes.
- Posts only when a release tag or release ID changes; it does not repost the same release.
- Uses the first `.apk` release asset as the direct download button when one exists.
- Otherwise, the download button opens the GitHub release page.
- Includes project description, concise release notes, release link, and source-code link.
- Saves the last published release per repository in `.github/telegram-release-state.json`.
- On the first run, records existing releases without posting old announcements. Only releases published after initialization are announced.

This is a release publisher, not a spam tool: it posts only release announcements from your own public repositories.

## One-time setup

1. Create a Telegram bot with [@BotFather](https://t.me/BotFather), or use a bot you control.
2. Add that bot to [@nbmodss](https://t.me/nbmodss) as an administrator with permission to **Post Messages**.
3. In this GitHub repository, open **Settings → Secrets and variables → Actions → New repository secret**.
4. Add a secret named exactly `TELEGRAM_BOT_TOKEN` and paste the bot token as its value.
5. Do not put the token in source code, commits, issues, or chat messages. If it is exposed, revoke it through BotFather and replace the GitHub secret.
6. Open **Actions → Telegram Release Publisher → Run workflow** to run the initial setup.
7. Confirm the workflow succeeds. The first run only initializes the release history; it does not send old release announcements.

No `GITHUB_TOKEN` secret needs to be created manually. GitHub Actions supplies it automatically. The workflow has `contents: write` permission so it can commit the deduplication state file.

## How to test

After the initial workflow run, publish a new GitHub Release in one of your public repositories. The next scheduled check (within about 30 minutes) should post it to `@nbmodss`.

If the workflow fails, open **Actions → Telegram Release Publisher → the failed run** and inspect the step log. Never paste your bot token into an issue or a log.

## Configuration

- Owner: `GITHUB_OWNER` (currently `nadjmbo-pixel`)
- Channel: `TELEGRAM_CHANNEL_ID` (currently `@nbmodss`)
- Schedule: every 30 minutes in `.github/workflows/telegram-release-publisher.yml`

Private repositories are intentionally excluded. The workflow does not upload APK files itself; a direct APK button appears when an APK is attached to the GitHub Release assets.
