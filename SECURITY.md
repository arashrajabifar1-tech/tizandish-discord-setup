# Security policy

- Never commit Discord bot tokens, webhook URLs, personal access tokens, or real `.env` files.
- Store credentials only as GitHub Actions repository secrets.
- Do not grant the setup bot the Administrator permission.
- Invite the bot only to the intended Discord server.
- Review the dry-run log before setting `confirm_apply=true`.
- The setup is additive: it creates missing resources and does not delete or edit existing resources.
- Private team and beta channels explicitly deny `@everyone` visibility at channel level.
- Newly created roles have no Discord permissions and are never assigned automatically.
- Rotate the bot token immediately if it is exposed.

Report security issues privately to the repository owner; never post credentials in public issues.
