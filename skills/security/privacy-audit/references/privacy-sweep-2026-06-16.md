# Privacy Sweep Results — 2026-06-16

## Public Repos Scanned

| Repo | Visibility | Personal Info Found |
|------|-----------|-------------------|
| GentechLabs/gentechlabs.github.io | PUBLIC | Email, LinkedIn, Wallet, CMC key, GitHub token |
| GentechLabs/speech-engine | PUBLIC | ElevenLabs API key |
| GentechLabs/gentech-hub | PUBLIC | Clean |
| GentechLabs/genTech-agent-kit | PUBLIC | Clean |
| GentechLabs/cmc-strategy-engine | PUBLIC | Clean |
| GentechLabs/Agent-Arena | PUBLIC | Clean |
| Gentech-Labs/hermes-brain | PRIVATE | Safe |

## Critical Findings

### API Keys (PUBLIC)
1. **speech-engine `.env`**: ElevenLabs `bb158b...98674`
2. **gentechlabs.github.io `cmc-api-key.env`**: CMC `ff52c5...d55`
3. **gentechlabs.github.io `github-token.env`**: GitHub `ghp_Un...dsPl`

### Personal Info (PUBLIC)
- Email `<your-email>` in 3 portfolio HTML (intentional)
- LinkedIn `linkedin.com/in/protojay` in 3 portfolio HTML (intentional)
- Wallet `0x7ebff188...1296a` in 6 scripts
