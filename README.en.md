# Tizandish Discord Server Setup

A lightweight, repeatable GitHub Actions tool for preparing the initial structure of a Discord community — without a permanently running server or hosting.

**Documentation:** [فارسی](README.md) · [Detailed Persian guide](README.fa.md) · [Security policy](SECURITY.md)

## What it creates

- 5 categories and 17 text or voice channels
- 4 starter roles: Project Manager, Developer, Beta Tester, and Collaborator
- Welcome messages, community rules, a project directory, and bug-report templates
- Team and beta channels with explicit access restrictions for `@everyone`
- A manual, two-step workflow: preview with a dry run, then apply changes

## Safety by design

- Existing channels, categories, and roles are not deleted, renamed, or overwritten.
- Welcome messages are posted only in channels created by that workflow run.
- Roles are not automatically assigned to users.
- Discord Administrator permission is not required.
- The bot token is stored in GitHub Actions Secrets.
- Newly created roles do not receive administrative permissions.

## Setup

1. Create an application and bot in the [Discord Developer Portal](https://discord.com/developers/applications).
2. Invite the bot to your server with only the permissions required by the setup workflow.
3. In the GitHub repository, open **Settings → Secrets and variables → Actions** and add:
   - `DISCORD_BOT_TOKEN`
   - `DISCORD_GUILD_ID`
4. Open **Actions** and run **Prepare Tizandish Discord Server** with `confirm_apply=false`.
5. Review the dry-run report. Only after checking the proposed changes, start a separate run with `confirm_apply=true`.

## Security

Never commit a bot token or webhook URL to source files, issues, pull requests, or public messages. Keep secrets in GitHub Actions Secrets and rotate any credential that may have been exposed.

## Contributing

Bug reports and focused pull requests are welcome. Include the workflow run, expected behavior, actual behavior, and sanitized logs when reporting a problem. Do not include tokens, webhook URLs, or private server data.
