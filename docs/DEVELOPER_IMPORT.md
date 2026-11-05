# Easy developer pack import

This guide applies only to the separate improvement checkout and its development
APK, **PackRAG Improved** (`org.packrag.product.improved`). The original application
and its stored packs are separate. No model weights or owner packs are migrated.

## Prepare and check a pack without a signing key

From the new checkout, with the existing Python environment:

```powershell
& '..\.venv-pack\Scripts\python.exe' -m scripts.developer_import prepare 'path\to\input.kpack' --out 'export\my-development.kpack' --version 1.0.1
& '..\.venv-pack\Scripts\python.exe' -m scripts.developer_import validate 'export\my-development.kpack'
```

The input must already contain a compatible knowledge database, embeddings and
manifest. This command does not turn an arbitrary PDF into a retrieval-ready pack.
It creates a new unsigned archive, validates it completely and prints its transport
hash and `publisher_authenticated: false`. The original input is not changed. If
the input was signed, the preparation command deliberately removes that signature
without claiming to authenticate it. Ordinary import never silently ignores a bad
signature. Use a new semantic version when you change content; this preserves the
identity of source material already used in previous answers. Outputs are never
overwritten. `--version` is optional for the first import.

## Import on Android

Install the new development APK once. It coexists with the original app:

```powershell
adb -s DEVICE_SERIAL install -r product/android/app/build/outputs/apk/debug/app-debug.apk
adb -s DEVICE_SERIAL push export/my-development.kpack /sdcard/Download/my-development.kpack
```

Open **PackRAG Improved → menu → Import knowledge pack → Downloads**, then select
the file. No publisher-key registration or signature ceremony is needed. Installed
pack details and import progress explicitly identify an unsigned developer pack.
The existing activation, deactivation, version and source-viewing controls remain.
The emulator uses the same commands with its serial, when an appropriate emulator
native APK is built. This change does not make an ARM-only APK compatible with x86.

The development app still needs the existing local generator/embedding assets for
actual answers. Import validation and the new registry instrumentation check do not
need to load model weights. Release/demo builds still reject unsigned packs.

## Host API

```python
from pathlib import Path
from product.packrag.packs import VerifiedPack

with VerifiedPack(Path('export/my-development.kpack'), [], developer_mode=True,
                  allow_unsigned_development=True) as pack:
    print(pack.audit['trust_basis'])  # DEVELOPMENT_UNSIGNED
    # Activate this pack in SessionRegistry and use the existing runtime/backend.
```

Both flags are required. Signed inputs still require their actual pinned public
key, even when unsigned development import is enabled. Use the explicit preparation
command if you intentionally want an unsigned development copy.

## What changed, and the exact tradeoff

| Restriction | Change | Consequence |
|---|---|---|
| A pack must contain `manifest.sig` | Optional only under the developer unsigned policy | No publisher authentication for unsigned packs |
| Publisher key must be registered before trying a development pack | Not required when the signature is absent and the developer policy is enabled | Publisher name/key fields are unverified descriptive metadata |
| Import/source UI assumes every pack is signed | Neutral import wording, explicit unsigned stage and persisted trust label | Honest distinction between integrity and identity |
| Fork debug APK replaces the original app | Separate application ID and test-provider namespace | Original app/data remain available; assets must be configured in the new app |

Nothing else has been removed for I1. Safe paths, bounded parsing, payload hashes,
schema/SQLite/index consistency, embedding-profile compatibility, read-only evidence,
atomic registry transactions, version identity and output/citation checks remain.
Checksums cannot protect an unsigned pack if someone replaces both its content and
manifest. Neither checksums nor signatures prove knowledge quality. This is a
developer convenience path, not a newly claimed trusted-public-pack distribution system.

This is an explicit development transport extension, not a signature-valid v1.3
release pack. Unsigned publisher, authority and review metadata are supplied by the
pack author and may affect existing retrieval/conflict logic; the application has
not cryptographically established who made those assertions. The developer chooses
the content being tested. Do not interpret the retained publisher-key field as
proof of ownership or the unsigned mode as equivalent to signed-only trust.

Evidence and exact test status are linked from `STATUS.md`. Full architecture and
answer-quality improvements remain separate milestones; easier import alone does
not solve reasoning, retrieval or conversation-memory defects.
