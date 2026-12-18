#!/usr/bin/env python3
"""get_token.py — one-time Google Calendar OAuth consent. RUN ON THE MAC HOST,
not the container.

Why the host: the InstalledApp flow opens a browser and listens on a localhost
redirect. Both live on the Mac, not inside the Docker container.

What it does:
  * Runs the OAuth InstalledApp flow against your Desktop OAuth client secret.
    The gmail skill's client works: enable the Google Calendar API in the same
    Cloud project and pass the same client-secret JSON.
  * Requests exactly one scope: calendar.readonly. The token cannot create,
    change or delete anything.
  * PRINTS the credential as three env vars for you to paste into the kit's
    .env. Nothing is written to disk.

Usage (via uv, which resolves the deps):
  uv run get_token.py /path/to/client_secret.json
  → prints GCAL_CLIENT_ID / GCAL_CLIENT_SECRET / GCAL_REFRESH_TOKEN
"""
from __future__ import annotations

import argparse
import os
import sys

SCOPE_READONLY = "https://www.googleapis.com/auth/calendar.readonly"
SCOPES = [SCOPE_READONLY]


def main() -> int:
    ap = argparse.ArgumentParser(
        description="Mint the read-only Google Calendar credential.")
    ap.add_argument("client_secret", help="path to the Desktop OAuth client "
                    "secret JSON downloaded from Google Cloud Console")
    args = ap.parse_args()

    if not os.path.isfile(args.client_secret):
        print(f"error: client secret not found: {args.client_secret}",
              file=sys.stderr)
        return 1

    try:
        from google_auth_oauthlib.flow import InstalledAppFlow
    except ImportError:
        print("error: google-auth-oauthlib is not installed.\n"
              "Run this script with uv (`uv run get_token.py ...`).",
              file=sys.stderr)
        return 1

    flow = InstalledAppFlow.from_client_secrets_file(args.client_secret, SCOPES)
    creds = flow.run_local_server(port=0, prompt="consent")

    granted = set(creds.scopes or [])
    extra = granted - set(SCOPES)
    if extra:
        print("warning: Google granted scopes beyond calendar.readonly: "
              + ", ".join(sorted(extra)) + "\nThe skill refuses to run with "
              "them. Re-consent and grant only calendar.readonly.",
              file=sys.stderr)

    refresh_token = creds.refresh_token
    if not refresh_token:
        print("error: no refresh_token returned. Revoke the app's access at "
              "https://myaccount.google.com/permissions and re-run.",
              file=sys.stderr)
        return 1

    try:
        from multiplai_core.log_utils import log_event
        log_event("gcal", "mint", "minted calendar credential via get_token.py",
                  scopes=sorted(granted))
    except Exception:  # noqa: BLE001 — never let logging block the output
        pass

    print("\n# --- Add these to your kit .env (never commit) ---")
    print(f"GCAL_CLIENT_ID={flow.client_config['client_id']}")
    print(f"GCAL_CLIENT_SECRET={flow.client_config['client_secret']}")
    print(f"GCAL_REFRESH_TOKEN={refresh_token}")
    print("# scopes granted:", ", ".join(sorted(granted)))
    print("# Then restart the container and ask what is on your calendar today.\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
