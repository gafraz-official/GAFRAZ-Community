# GAFRAZ Community Edition

**Your Partner from Reconnaissance to Security Intelligence.**

GAFRAZ Community Edition is a compiled Linux desktop application for authorized domain and URL reconnaissance and security assessment.

## Current release — 1.0 Beta 2

Version: **1.0.0b2**. See the [published Beta 2 release](https://github.com/gafraz-official/GAFRAZ-Community/releases/tag/v1.0.0b2), including the GAFRAZ Framework migration, centralized authorization and scope controls, bounded target handling, persistent evidence and reporting. The release publisher reports Kali Linux end-to-end authorized testing. Dedicated IPv4/CIDR assessment workflows remain beyond Beta 2.

Official release artifacts:

- [Debian/Kali AMD64 package](https://github.com/gafraz-official/GAFRAZ-Community/releases/download/v1.0.0b2/gafraz-community_1.0.0.b2_amd64.deb)
- [Standalone 64-bit Linux archive](https://github.com/gafraz-official/GAFRAZ-Community/releases/download/v1.0.0b2/gafraz-1.0.0b2-linux-x86_64.tar.gz)
- [Official SHA256SUMS](https://github.com/gafraz-official/GAFRAZ-Community/releases/download/v1.0.0b2/GAFRAZ-1.0.0b2-SHA256SUMS.txt)

Verify checksum before installation. The application source code is not published in this repository; application binaries and release artifacts are not modified by website changes.

## Website

Canonical website: https://gafraz.com/

- Technical guides: /guides/
- Product documentation: /docs/
- Searchable directory: /directory/
- Local purchasing tools: /tools/
- Privacy and affiliate disclosure: /privacy/ and /affiliate-disclosure/

Use only authorized systems. Do not assess third-party assets without explicit written permission and scope. Contact gafraz.official@gmail.com for reproducible, redacted beta feedback.

## Website maintenance

Use a development branch, regenerate the resources with Python 3, run the static audit, then package only public files.

```sh
python3 scripts/build_resources.py
python3 scripts/check_site.py
python3 scripts/package_site.py
```

See [DEPLOYMENT.md](DEPLOYMENT.md) for the release gates and rollback. No build dependency, client analytics, merchant tracking, DNS changes or application package builds are needed.
