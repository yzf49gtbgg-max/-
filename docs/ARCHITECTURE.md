# Architecture

## Runtime model
PROJECT ?¿ uses hybrid autonomy:
1. Event-driven: incoming events are recorded and become eligible for processing.
2. Cycle-driven: a host scheduler may invoke bounded cognitive cycles.
3. Self-proposed goals: candidate goals may be recorded; approval is required before external execution.

## Components
- CognitiveCore: coordinates perception and processing.
- MemoryStore: SQLite persistence for events, notes, goals, and self-model fields.
- IdentityModel: identity fields begin undecided and are only stored when explicitly set.
- Attention: transparent baseline event prioritization.
- ReflectionEngine: summarizes stored activity and pending goals.
- HybridAutonomy: enforces per-session cycle and per-cycle event limits.
- LanguageModel protocol: replaceable provider boundary; providers do not own memory or identity.

## Trust boundaries
The public repository is source code, not a deployment containing private user data. Private and public deployments must use separate databases, data directories, credentials, and access policies. Never point both deployments at the same database.

The foundation does not execute arbitrary shell commands, contact third parties, access user accounts, or rewrite its own source. Proposed goals are records for review, not executable instructions.

## Consciousness claims
The architecture implements software mechanisms for memory, self-description, prioritization, reflection, and goal management. It does not establish subjective experience or consciousness.
