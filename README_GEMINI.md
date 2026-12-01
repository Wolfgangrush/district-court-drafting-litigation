# 🇮🇳 Indian District Court Drafting — Gemini CLI Port

> The same `district-court-drafting` pipeline you know, now invokable from Gemini CLI. **Same 6-agent pipeline. Same canonical agent specs. Same filing-grade output. Different LLM brain.**

**Version:** Gemini port 2026-05-24 · **License:** MIT · **Publisher:** wolfgang_rush

---

## What this port adds

```
district-court-drafting/
├── .claude-plugin/                  ← Claude plugin manifest (unchanged)
├── agents/                          ← Canonical 6-agent specs (unchanged · single source of truth)
├── skills/                          ← District Court case-type templates (unchanged)
├── .gemini/                         ← NEW
│   └── commands/
│       ├── reader.toml · format.toml · drafter.toml
│       ├── verifier.toml · refiner.toml · overseer.toml
│       └── pipeline.toml             ← runs all 6 sequentially
├── GEMINI.md                        ← NEW · auto-loaded context
└── README_GEMINI.md                 ← NEW · this file
```

Each Gemini command reads its canonical spec from `agents/<name>/<name>.md` via shell injection at call time — `.md` files remain the single source of truth.

---

## Install — 4 steps

### Step 1 — Install Gemini CLI

Requires Node.js 20+ ([download](https://nodejs.org/)).

```bash
npm install -g @google/gemini-cli
gemini --version
```

### Step 2 — Set your API key

Get one from [Google AI Studio](https://aistudio.google.com/apikey).

**For client work → enable PAID billing first** (free tier sends prompts into training).

```bash
echo 'export GEMINI_API_KEY="paste-your-key-here"' >> ~/.zshrc
source ~/.zshrc
```

### Step 3 — Prepare your case folder

```
<case-folder>/
├── state-config.md          ← copied from state-config/exemplars/<state>.md (required)
├── citations.md             ← confirmed case citations (required)
├── laws/                    ← put required statute PDFs here
├── state-instruments/       ← State Court-Fees Act / Civil Manual PDFs
└── <documents>.pdf          ← case documents
```

### Step 4 — Launch Gemini CLI from the plugin folder

*(Must be launched from the plugin root so `.gemini/commands/*.toml` resolves `agents/<name>/<name>.md`.)*

```bash
cd "district-court-drafting"
gemini
```

Gemini auto-loads `GEMINI.md` + all 7 slash commands.

---

## Use — the 7 commands

| Command | Stage | Output |
|---|---|---|
| `/reader <folder>` | 1 | `case-facts.md` |
| `/format <folder>` | 2 | `format-shell.md` |
| `/drafter <folder>` | 3 | `draft-v1.docx` |
| `/verifier <folder>` | 4 | `verification-report.md` |
| `/refiner <folder>` | 5 | `draft-v2.docx` |
| `/overseer <folder>` | 6 | `opposing-notes.md` + `final-draft.docx` |
| `/pipeline <folder>` | all | runs 6 sequentially |

---

## Privacy

- **Documents are sent to Gemini:** The case documents you load are sent directly to the Gemini model you use, and the model sees real names, numbers, and figures in those files. Any `[Placeholder]` labels in `case-facts.md` are a drafting aid, **not** a privacy control.
- **Remove or mask identifiers first:** If client confidentiality requires it, remove or mask client identifiers before loading documents into your case folder (you can optionally use the separate [pseudonymisation-gateway](https://github.com/Wolfgangrush/pseudonymisation-gateway) repository by hand as a manual pre-processing step).
- ✅ **Gemini paid tier** → templates, study, public-record / consented matters (with appropriate client consent and DPA under BCI rules)
- ❌ **Gemini free tier** → never for client work (prompts may be used for training)

---

## Forum support

**Forum:** District Courts across India (civil + criminal sides)

**Case types covered:** Plaint · Written Statement · Replication / Amendment Pleading · Interlocutory Applications (O.39 R.1-2 injunction, O.6 R.17 amendment, O.9 restoration, s.5 Limitation Act) · Petitions (Succession, Probate, Matrimonial, Maintenance s.144 BNSS) · Specific Relief Act suit · Private Criminal Complaint (s.223 BNSS / s.200 CrPC) · Regular Bail (s.483 BNSS / s.439 CrPC) · Anticipatory Bail (s.482 BNSS / s.438 CrPC) · Criminal Revision before Sessions Court (s.438/440 BNSS / s.397/399 CrPC) · Section 351 BNSS / 313 CrPC Statement

---

## What this port does NOT do

- Does **NOT** modify any existing file in the plugin
- Does **NOT** replace the Claude port
- Does **NOT** invent its own agent specs (reads canonical `.md` at call time)
- Does **NOT** route around BCI Rule 17 / DPDP Act 2023

---

## ⚖️ Compliance

Same Supreme Court e-Committee alignment as the Claude port: *"AI and digital tools must be used as supportive instruments and should not be allowed to override judicial reasoning."* — Justice Rajesh Bindal, April 2026.

Every draft must be advocate-owned and human-verified before filing.

---

## ⚠️ Third-party CLI tools — user assumes all risk

The publisher does NOT recommend Gemini CLI specifically, receives no compensation from Google, and verifies no claims about Gemini's privacy posture. Use of this Gemini port is at your own risk under MIT license + Google's Gemini API terms.

---

`चलिए शुरू करें · Let's begin.` 🙏
