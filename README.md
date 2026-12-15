# Sign in with Google for EvenRel

[plugin.json](plugin.json) is a declarative authentication plugin. It adds
a way to register or sign in to an EvenRel User. EvenRel runs the protocol,
checks its MFA policy and issues the session.

## Configure Google

Create a **Web application** client using [Google's OpenID Connect guide](https://developers.google.com/identity/openid-connect/openid-connect).
Register the exact callback URI assigned to this identity source under
**Authorized redirect URIs**. Configure the consent screen and include your
test users while the client remains in testing.

EvenRel requests `openid email profile` and checks the signed ID token against
the configured issuer, client ID, nonce, lifetime and keys. The identity is
the verified `sub` within this source. Profile names and addresses are optional
hints. Google may mark a third-party address as verified without ongoing
control of that mailbox. Never use it to merge or recover accounts.

Compare the [discovery document](https://accounts.google.com/.well-known/openid-configuration)
with the three declared hosts before trusting the artifact.

## Verify and install

Use a version of the [EvenRel CLI](https://github.com/evenrel/evenrel)
that supports the v1 plugin contract. Check this source locally with
`python3 check.py` and `evenrel plugin validate plugin.json`. A source
checkout is unsigned.

For a signed distribution, obtain the publisher key through an independent
trusted channel. Keep the original bytes, including line endings.

```sh
evenrel plugin verify plugin.json --public-key publisher.pub --signature plugin.sig
evenrel plugin install --help
```

Compare the reported publisher fingerprint and trust digest with the
approved values. Follow the [installation instructions](https://github.com/evenrel/evenrel/tree/main/plugin#identity-and-installation)
using an authorized Operator session. Supply the OAuth client secret on
standard input from a secure credential source. Keep credentials outside
the manifest and repository.

The new source starts disabled. Register its returned `redirect_uri`
exactly before running `evenrel plugin enable`. Test sign-in and recovery
in an isolated instance before enabling access for users.

Rotating the secret keeps the identity namespace. Changing the client ID
requires a namespace review. Retain an independent Operator recovery path.

## Prepare a signed archive

Version 1.0.0 uses `evenrel.plugin.v1`. CI builds the
[tested EvenRel CLI](https://github.com/evenrel/evenrel/tree/945e8ec8a3602e4354639871954a14edae8b6a82)
and exercises signing and verification with a disposable key. No CI test
key or archive is a release. Review any change of the pinned host revision.

On an isolated signing host, validate the reviewed checkout. Keep the signing
seed in a private directory outside the repository. Set `KEY_DIR` and `OUT`
to separate protected directories. Use a previously approved publisher public
key and put the trusted EvenRel executable on `PATH`.

```sh
python3 check.py
evenrel plugin validate plugin.json --json
evenrel plugin sign plugin.json --private-key "$KEY_DIR/publisher.seed" --signature "$OUT/plugin.sig"
python3 -B bundle.py --public-key "$KEY_DIR/publisher.pub" --signature "$OUT/plugin.sig" \
  --output "$OUT/plugin-google-1.0.0.zip"
```

The archive contains only `plugin.json`, `plugin.sig` and `SHA256SUMS`.
Compare the reported key fingerprint and trust digest against the approval
record. Recipients must independently obtain the trusted public key and run
`evenrel plugin verify` after unpacking. A checksum only detects corruption.
Use a new version for each release. An in-place upgrade preserves bindings
only when the signer and trust digest stay unchanged. For a policy change,
approve a separate source and link it before withdrawing the old one.
