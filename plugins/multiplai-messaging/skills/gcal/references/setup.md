# Google Calendar credential setup (one time, needs the user's Google account)

The skill uses an OAuth credential scoped to `calendar.readonly` only. Like the
gmail skill's, it is three values: a client id, a client secret, and a
long-lived refresh token. The consent step needs a browser and a localhost
redirect, so it runs on the **Mac host**, not in the container.

## 1. Google Cloud (once)

If you already set up the gmail skill, use the same Cloud project and OAuth
client:

1. <https://console.cloud.google.com> → your project → **APIs & Services →
   Library → Google Calendar API → Enable**.
2. Use the same client-secret JSON you downloaded for Gmail. You do not need a
   new OAuth client.

Starting fresh: create a project, enable the Google Calendar API, set the
**OAuth consent screen** to External + Testing with your address as the only
test user, then **Credentials → Create OAuth client → Desktop app** and download
the client-secret JSON.

## 2. Mint the credential (on the Mac host)

```bash
uv run --project "<plugin>/skills/gcal/scripts" "<plugin>/skills/gcal/scripts/get_token.py" /path/to/client_secret.json
```

`<plugin>` is the installed multiplai-messaging plugin path or the repo checkout.
Approve the one scope in the browser. It prints:

```
GCAL_CLIENT_ID=...apps.googleusercontent.com
GCAL_CLIENT_SECRET=...
GCAL_REFRESH_TOKEN=1//...
```

Nothing is written to disk.

## 3. Add them to the kit `.env`

Paste the three lines into `$CLAUDE_MULTIPLAI_HOME/.env`. `claude.sh` forwards
every variable declared there into the container. Restart the container, then
ask what is on your calendar today.

## Why a separate token from Gmail

The gmail skill refuses any token with a scope beyond `gmail.compose` and
`gmail.readonly`, and this skill refuses any scope beyond `calendar.readonly`.
One token with both sets of scopes would fail both checks. Two tokens from the
same OAuth client keep each skill's check simple and strict.

## Notes

- **Refresh-token expiry in Testing mode:** an app in Testing mode can have its
  refresh tokens expire after 7 days. If the skill starts failing with an auth
  error about a week in, re-run `get_token.py`.
- The refresh token is a secret. Never commit it and never paste it into chat.
