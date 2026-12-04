<!-- SPDX-FileCopyrightText: 2026 sia9r
SPDX-License-Identifier: Apache-2.0 
MORP-Project: MORP
MORP-File-ID: MORP-FILE-EAD3A2EF58990AA9
-->

# Security policy
Do not report vulnerabilities in public issues. Contact the maintainer privately through the contact method listed on the GitHub profile. Never publish access tokens or secrets.


## Provenance signing keys

Never commit Ed25519 private keys or passphrases. Keep encrypted offline backups, restrict filesystem permissions, rotate keys if exposure is suspected, and publish the trusted public-key fingerprint through an independent channel. A signature is only as trustworthy as the process used to authenticate its public key.
