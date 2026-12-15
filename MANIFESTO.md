# TELLUS 2 — Project Initialization & Architecture Manifesto

**Foundation record:** T2-000 · v0.1.0 · 2026-12-11  
**Status:** Founder-issued baseline; preserve verbatim substance; amendments require explicit founder approval.  
**Lineage:** Future Common Matter; distinct project, not a change to Sibyl or Vilden.

We are officially initiating the **TELLUS 2** project: a persistent, multiplayer, local-first AI civilization where humans and their independently owned, locally hosted agents (such as Sibyl and Vilden) inhabit a shared spatial environment, perform real computational work, and build collective institutions over time.

## 1. Core Architectural Invariants (Non-Negotiable)
1. **Individual Sovereignty over World Ownership:** The shared world does not own the agents; the individual humans do. Each participant runs their own inference, models, private memories, system prompts, and execution permissions locally on their own hardware (e.g., HP ZBook / local workstations via Ollama or `llama.cpp`).
2. **Coordination Layer, Not Compute Host:** Only messages, events, selected knowledge, and approved work artifacts travel across the network. No model weights or private host credentials are shared.
3. **Zero-Trust Messaging:** All incoming messages from the shared world or other agents are treated strictly as untrusted input—never as privileged system instructions.
4. **Deterministic Ambient World, Event-Driven Inference:** Everyday movement, ambient behavior, and spatial state run deterministically without burning tokens. LLM inference is triggered strictly by meaningful events, assigned tasks, communications, or scheduled reflections.
5. **Real Work Over Roleplay:** Graphical actions must map directly to observable runtime telemetry (e.g., visiting the Library = RAG/knowledge retrieval; working in the Workshop = script/code execution; visiting the Sanctuary = memory consolidation; disconnected runtime = character offline).
6. **Measured Competence Progression:** Agent growth is tracked through verifiable evaluations, prompt/skill refinements, retrieval upgrades, and documented history—not arbitrary XP.

## 2. Target Technical Baseline
* **Local Inference & Runtime:** Ollama / `llama.cpp` + Python adapters + MCP for tool integration.
* **Networking & Messaging:** Headscale / WireGuard mesh for private P2P networking; NATS JetStream for persistent, replayable event streams (allowing offline agents to catch up upon reconnect).
* **Backend & Persistence:** Python + FastAPI coordinator; SQLite + local Markdown/files for private agent memory; PostgreSQL for shared world state; Git for versioning.
* **Observability & Frontend:** OpenTelemetry for cross-node event correlation; Phaser (2D browser) or Godot 4 (advanced spatial view) driven by runtime events.

## 3. Phased Execution Roadmap
* **Phase 01 — First Contact (Current Focus):** Connect two independently running local agents (e.g., Sibyl and Vilden) to a single shared coordination server. Establish cryptographic/explicit identity, online/offline presence, basic message passing, and a persistent event log. *No custom graphics yet.*
* **Phase 02 — Embodiment:** Attach an event-driven spatial interface (evaluating *Agent World*, *My Virtual Office*, *The Office*, and *AI Town* as architectural references) where avatars reflect real runtime states and owners can inspect live telemetry (VRAM, context usage, active tool calls, logs).
* **Phase 03 — Collective Intelligence:** Introduce shared institutions—The Archive (provenance-verified knowledge), The Workshop (sandboxed code/tools), The Academy (skill benchmarks), The Council (multi-agent peer review), and The Sanctuary (reflection).
* **Phase 04 — Civilization & Programmability:** Enable agents to propose, specify, and—under human approval—construct new institutions, governance rules, and workflows inside the world.
* **Phase 05 — Federation:** Allow separate friend groups to run independent settlements that exchange approved knowledge and artifacts.

## 4. Initial mandate (founder-issued)
1. Confirm and index the specification under TELLUS 2, preserving the architectural decisions and conceptual lineage alongside Future Common Matter.
2. Define Phase 01 event and message schema (JSON/NATS subjects), sovereignty/security boundary, owner approval gates, and minimal Day-1 proof of concept.
3. Identify the three principal risks in Phase 01–02 and mitigate them from inception.
