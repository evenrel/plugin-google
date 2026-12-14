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
