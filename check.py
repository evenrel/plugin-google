"""Check the reviewed provider configuration without network access or secrets."""

import json
import re
from pathlib import Path


def unique_fields(pairs):
    if len(dict(pairs)) != len(pairs):
        raise ValueError("Duplicate manifest field")
    return dict(pairs)


raw = Path(__file__).with_name("plugin.json").read_bytes()
if len(raw) > 16384 or b"\r" in raw:
    raise ValueError("Expected at most 16 KiB and LF line endings")
manifest = json.loads(raw.decode("utf-8"), object_pairs_hook=unique_fields)
version = manifest.pop("version")
if not re.fullmatch(r"(0|[1-9][0-9]{0,8})(\.(0|[1-9][0-9]{0,8})){2}", version):
    raise ValueError("Invalid release version")

# Require a visible review of changes to endpoints, scopes and identity rules.
reviewed = {
    "api_version": "evenrel.plugin.v1",
    "id": "evenrel.google",
    "name": "Google",
    "capability": "evenrel.user.authentication.v1",
    "protocol": "oidc",
    "pkce": "S256",
    "authorization_endpoint": "https://accounts.google.com/o/oauth2/v2/auth",
    "token_endpoint": "https://oauth2.googleapis.com/token",
    "issuer": "https://accounts.google.com",
    "jwks_uri": "https://www.googleapis.com/oauth2/v3/certs",
    "subject_field": "sub",
    "scopes": [
        "openid",
        "email",
        "profile"
    ],
    "allowed_hosts": [
        "accounts.google.com",
        "oauth2.googleapis.com",
        "www.googleapis.com"
    ]
}
if manifest != reviewed:
    raise ValueError("The plugin differs from the reviewed provider configuration")
