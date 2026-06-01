# raccoonX - AI CAD Copilot

raccoonX is a standalone desktop AI CAD copilot application.

Users describe a CAD object in plain English or upload a rough sketch/image. The app asks clarification questions, generates multiple design options with simple 3D previews, and creates a real CAD model using FreeCAD Python scripting.

MVP1 focuses on a local-first working desktop prototype.

## MVP1 Goal

- Tauri + React + TypeScript desktop frontend
- Python + FastAPI local backend
- OpenAI-first LLM integration with provider-friendly architecture
- Local test login and local project storage
- FreeCAD Python scripting through a validated CAD plan pipeline
- Text-to-CAD, sketch-to-prompt, design option previews, and STEP/STL export

## Safety Rule

MVP1 must never execute raw LLM-generated CAD code directly.

Required CAD pipeline:

```txt
LLM response
-> structured CAD plan JSON
-> validator
-> FreeCAD Python script generator
-> FreeCAD execution
-> exported files
```

## Current Status

Phases 1-12 are complete.

- `apps/desktop` for the Tauri + React + TypeScript + Vite app
- `backend` for the FastAPI service
- `app-data` for local-first user and project files
- `.env.example` and `.gitignore`
- Backend endpoints for health, local login, settings, and projects
- Backend endpoints for templates, prompt sessions, CAD plan validation, DFM placeholder, and export status
- React UI flow for Login, Dashboard, and Workspace
- Local filesystem project creation with JSON metadata
- Prompt saving from the workspace AI sidebar
- OpenAI-powered clarification questions and design option generation
- React Three Fiber primitive previews for generated design options
- CAD plan JSON generation, deterministic FreeCAD script generation, FreeCAD execution, and local FCStd/STEP/STL exports
- Sketch/image-to-prompt conversion with OpenAI Vision and editable prompt handoff
- Local learning memory, JSONL training datasets, Obsidian-compatible Markdown vault, retrieval index files, and local learning bundle export
- Parametric CAD editing, AI edit patch interpretation, safe regeneration, and revision history
- Diagnostics, project health checks, logs viewer, safe repair, local backups, export bundles, and smoke scripts

Supabase, MongoDB, S3, Razorpay, and PostHog are not implemented yet.

## Prerequisites

- Node.js
- Rust and Cargo for Tauri desktop runs
- Python 3.11 or newer recommended

PowerShell note: if `npm` is blocked by script execution policy, use `npm.cmd`.

## Install And Run

### Frontend web shell

```powershell
cd apps/desktop
npm.cmd install
npm.cmd run dev
```

Open the Vite URL printed in the terminal, usually `http://127.0.0.1:5173`.

### Tauri desktop shell

```powershell
cd apps/desktop
npm.cmd run tauri dev
```

This requires Rust and Cargo to be installed.

### Backend

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Health check:

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
```

Expected response:

```json
{
  "app": "raccoonX",
  "status": "ok",
  "version": "0.1.0"
}
```

FastAPI docs are available at `http://127.0.0.1:8000/docs`.

## Phase 3 Local Storage

Local login creates:

```txt
app-data/
  users/
    local-test-user/
      profile.json
      settings.json
      projects/
```

Creating a project adds:

```txt
project-id/
  project.json
  prompts/
  cad/
  exports/
  revisions/
  memory/
  logs/
```

The backend is structured around swappable auth, metadata, and file stores. Phase 3 implements only local JSON metadata and local filesystem files; future MongoDB, Supabase, and S3 providers are placeholders.

## Phase 4 Backend Foundation

Phase 4 prepares the API contracts needed before AI generation:

- `GET /templates`
- `GET /templates/{template_id}`
- `POST /projects/{project_id}/prompt`
- `GET /projects/{project_id}/prompt-session`
- `POST /projects/{project_id}/clarification-session`
- `PATCH /projects/{project_id}/clarification-session`
- `GET /cad/allowed-operations`
- `POST /cad/validate-plan`
- `POST /dfm/3d-printing-check`
- `GET /projects/{project_id}/exports/status`
- `GET /ai/status`
- `POST /ai/projects/{project_id}/generate-clarifications`
- `PATCH /ai/projects/{project_id}/clarifications/answers`
- `POST /ai/projects/{project_id}/generate-design-options`
- `POST /ai/projects/{project_id}/select-design-option`
- `GET /projects/{project_id}/design-options`
- `GET /freecad/status`
- `PATCH /freecad/settings/{user_id}`
- `POST /cad-generation/projects/{project_id}/generate-plan`
- `POST /cad-generation/projects/{project_id}/generate-script`
- `POST /cad-generation/projects/{project_id}/run-freecad`
- `POST /cad-generation/projects/{project_id}/generate-and-run`
- `POST /sketch/projects/{project_id}/image-to-prompt`
- `GET /sketch/projects/{project_id}/image-to-prompt`
- `POST /sketch/projects/{project_id}/use-image-prompt`
- `POST /learning/projects/{project_id}/build`
- `GET /learning/projects/{project_id}/status`
- `POST /learning/users/{user_id}/build-all`
- `GET /learning/training/manifest`
- `POST /learning/export-bundle`
- `GET /memory/vault/status`
- `GET /cad-editing/projects/{project_id}/parameters`
- `PATCH /cad-editing/projects/{project_id}/parameters`
- `POST /cad-editing/projects/{project_id}/interpret-edit`
- `POST /cad-editing/projects/{project_id}/apply-edit`
- `POST /cad-editing/projects/{project_id}/edit-and-regenerate`
- `GET /revisions/projects/{project_id}`
- `GET /revisions/projects/{project_id}/{revision_id}`
- `POST /revisions/projects/{project_id}/{revision_id}/restore`
- `GET /diagnostics/app`
- `GET /project-health/projects/{project_id}`
- `POST /project-health/projects/{project_id}/repair`
- `GET /logs/projects/{project_id}`
- `GET /logs/projects/{project_id}/summary`
- `POST /backups/projects/{project_id}/create`
- `POST /backups/projects/{project_id}/export-bundle`

These endpoints save local prompt/session files, validate CAD plan JSON against the MVP operation whitelist, and return explicit placeholders for DFM/export features that are not implemented yet.

## Phase 5 AI Pipeline

Phase 5 adds an OpenAI-first provider layer using `gpt-4o-mini` by default. The backend reads `OPENAI_API_KEY` from the environment or local `.env`; it does not hardcode API keys.

The workspace AI flow is:

```txt
prompt saved
-> AI clarification questions
-> user answers form
-> AI design options
-> selected option
-> ready for CAD plan generation
```

AI outputs are stored locally under the project:

```txt
prompts/clarification_qa.json
prompts/design_options.json
prompts/selected_option.json
```

## Phase 6 Preview Rendering

Phase 6 renders design option `preview.shapes` descriptors in the frontend with React Three Fiber.

Supported preview primitives:

```txt
box
cylinder
sphere
```

Unsupported preview shapes are skipped safely and shown with a warning badge. Selecting a design option displays a larger concept preview in the main workspace preview panel. The app can reload existing `design_options.json` and `selected_option.json` through the design-options read endpoint.

## Phase 7-8 CAD Generation And Export

The selected design option can now move through the real CAD pipeline:

```txt
selected option
-> OpenAI CAD plan JSON
-> strict validator
-> deterministic FreeCAD Python script
-> FreeCADCmd execution
-> FCStd, STEP, and STL files
```

The app never executes raw LLM-generated Python. The LLM only produces structured CAD plan JSON; backend-owned code validates the plan and writes the FreeCAD script.

Generated CAD files are stored locally:

```txt
cad/plan.json
cad/script.py
cad/model.FCStd
cad/model.step
cad/model.stl
```

## Phase 9 Sketch To Prompt

Phase 9 adds sketch/image upload as an input path. Uploaded images are not converted directly into CAD. OpenAI Vision converts the image into an editable CAD prompt, then the normal prompt-to-CAD pipeline continues.

Sketch outputs are stored locally:

```txt
uploads/sketches/sketch_*.png
prompts/image_to_prompt.md
prompts/image_to_prompt_session.json
prompts/original_prompt.md
prompts/prompt_session.json
```

## Phase 10 Learning Memory

Phase 10 captures local project learning data without training a model or uploading anything to cloud services.

Per-project memory files:

```txt
memory/training_example.json
memory/training_example.md
memory/retrieval_index.json
memory/learning_summary.json
memory/user_feedback.json
```

Global local datasets:

```txt
app-data/training/cad_plan_dataset.jsonl
app-data/training/clarification_dataset.jsonl
app-data/training/design_options_dataset.jsonl
app-data/training/image_to_prompt_dataset.jsonl
app-data/training/freecad_success_dataset.jsonl
app-data/training/freecad_failures_dataset.jsonl
app-data/training/project_summary_dataset.jsonl
app-data/training/manifest.json
app-data/training/retrieval_manifest.json
```

The Obsidian-compatible vault is written to:

```txt
app-data/memory-vault/
```

Open that folder in Obsidian to review generated project notes. CAD binaries remain in project folders and are referenced by relative paths.

## Phase 11 Parametric Editing And Revisions

Phase 11 adds safe post-generation editing.

Manual parameter edits:

```txt
editable parameters
-> validated parameter update
-> revision snapshot
-> updated cad/plan.json
-> deterministic script regeneration
-> FreeCADCmd regeneration
-> refreshed FCStd/STEP/STL
```

AI edits:

```txt
natural language edit
-> structured CAD plan patch JSON
-> patch validator
-> full plan validation
-> revision snapshot
-> deterministic regeneration
```

The app still never executes raw LLM-generated code.

Revision snapshots are stored under:

```txt
revisions/rev_001/
  revision.json
  cad/
  prompts/
  logs/
```

The active latest model remains in `cad/`. Editing or restoring a revision marks learning memory stale so the user can rebuild learning memory for the latest project state.

## Phase 12 Stability And Diagnostics

Phase 12 adds local QA and recovery tools:

- Dashboard setup diagnostics for backend, app-data, OpenAI, FreeCAD, local storage, and learning manifest.
- Workspace project health checks for missing folders/files, stale learning memory, revision integrity, and CAD export consistency.
- Safe project repair that recreates missing folders and placeholder logs/memory files without overwriting CAD artifacts.
- Logs viewer for `generation.log` and `errors.log`.
- Local project backup and project export bundle creation.
- Python smoke scripts for backend and project pipeline checks.

Backup/export outputs:

```txt
app-data/backups/projects/{project_id}/backup_{timestamp}/
app-data/exports/project-bundles/{project_id}_{timestamp}/
```

Smoke scripts:

```powershell
cd backend
python -m app.scripts.smoke_test_backend
python -m app.scripts.smoke_test_project_pipeline
```

### Troubleshooting

- Backend not connected: start FastAPI with `uvicorn app.main:app --reload --host 127.0.0.1 --port 8000`.
- OpenAI missing: add `OPENAI_API_KEY` to local `.env`; diagnostics should show the key as configured after backend restart.
- FreeCAD missing: set the `FreeCADCmd` path in the workspace CAD generation panel.
- Broken project: open Project Health and run Repair Safe Issues. Repair will not recreate generated CAD or overwrite existing files.
- Failed CAD generation/edit: open Logs Viewer, check `errors.log`, fix setup or parameters, and retry.
- Stale learning memory: rebuild Learning Memory after edits or revision restore.

## Phase 10 Acceptance Criteria

- Login creates the local test user profile and settings.
- Dashboard loads recent projects from the backend.
- Dashboard loads templates from the backend.
- New Project and template project creation create real folders and `project.json` under `app-data`.
- Workspace opens with the created project name, saved-local status, and local filesystem storage badge.
- Start Clarification saves the prompt and generates AI clarification questions when `OPENAI_API_KEY` is configured.
- Missing OpenAI key returns a clear `OPENAI_API_KEY_MISSING` error.
- Clarification answers are saved locally.
- AI design options are generated and can be selected.
- Design option cards show primitive 3D previews.
- The selected option appears in the main preview panel.
- Selecting an option reveals Generate CAD Model.
- FreeCAD status and path configuration are available in the workspace.
- Successful CAD generation writes FCStd, STEP, and STL.
- Dashboard Upload Sketch creates a sketch project.
- Sketch Convert mode uploads PNG/JPG/JPEG/WEBP images up to 10 MB.
- OpenAI Vision returns an editable CAD prompt.
- Use This Prompt saves the image prompt into the normal prompt session.
- Build Learning Memory creates project training examples, retrieval indexes, JSONL datasets, and Obsidian-compatible notes.
- Export Bundle creates a local bundle under `app-data/exports/learning-bundles/`.
- Editable parameters load after CAD plan generation.
- Parameter edits create revision snapshots and can regenerate CAD.
- AI edits produce structured patches for confirmation before applying.
- Revision history lists snapshots and supports restore.
- Edits mark learning memory stale until it is rebuilt.
- Dashboard diagnostics show setup status.
- Project health checks and safe repair work from the workspace.
- Logs viewer reads project generation/error logs.
- Project backup and export bundle create local copy folders.
- Smoke scripts run from the backend.
- CAD allowed operations and STEP/STL placeholder status show in the workspace.
- Frontend build passes with `npm.cmd run build`.
- Python backend compiles.
- No model training, embeddings, cloud sync, Supabase account, MongoDB URI, or S3 credentials are required for learning memory export.

## What You Should See

- Login screen first.
- Dashboard after local login.
- Recent projects persist after creating a project.
- Workspace with project metadata and local storage status.
- Template cards create projects with starter prompts.
- Clarification questions appear in a form.
- Design option cards appear after answers are submitted.

## MVP1 Phase Roadmap

1. Project setup
2. Tauri + React UI shell
3. Local auth + project storage
4. FastAPI backend
5. OpenAI prompt/clarification pipeline
6. Design option previews
7. FreeCAD script generation
8. STEP/STL export
9. Sketch-to-prompt
10. Local learning memory, Obsidian vault, and training dataset export
11. Parametric editing, AI edit patches, regeneration, and revision history
12. Stability, diagnostics, project health, logs, backup/export, and smoke tests

## Future Placeholders

The following are intentionally not implemented yet: Supabase Google OAuth, Supabase sync, Razorpay, PostHog, Onshape, SolidWorks, pythonOCC/OCCT engine, real-time collaboration, advanced DFM, and technical drawings/GD&T.

## Next Step Prompt

Proceed with the next phase.
