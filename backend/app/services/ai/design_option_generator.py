from app.core.errors import ApiError
from app.core.logging import generation_log
from app.core.paths import user_projects_root
from app.models.design_option import DesignOption, DesignOptionsReadResponse, SelectedDesignOptionSummary
from app.services.ai.prompts import DESIGN_OPTIONS_SYSTEM_PROMPT
from app.services.llm.base import LLMProvider
from app.services.prompt_sessions.prompt_session_store import PromptSessionStore
from app.services.storage.local_project_metadata_store import (
    LocalProjectMetadataStore,
    iso_now,
    read_json,
    write_json,
)

ALLOWED_PREVIEW_SHAPES = {"box", "cylinder", "sphere"}


class DesignOptionGenerator:
    def __init__(self, llm_provider: LLMProvider) -> None:
        self.llm_provider = llm_provider
        self.project_store = LocalProjectMetadataStore()
        self.prompt_store = PromptSessionStore()

    def generate(self, user_id: str, project_id: str, option_count: int) -> list[DesignOption]:
        self.project_store.get_project(user_id, project_id)
        session = self.prompt_store.get_prompt_session(user_id, project_id)
        clarification = self._load_answered_clarification(user_id, project_id)
        option_count = max(1, min(option_count, 4))

        schema_hint = {
            "options": [
                {
                    "id": "option_a",
                    "name": "Minimal Phone Stand",
                    "description": "A simple angled phone stand with a stable rectangular base.",
                    "style": "minimal",
                    "estimated_parameters": {"width_mm": 75, "height_mm": 120},
                    "pros": ["Easy to 3D print"],
                    "cons": ["Less reinforced than other options"],
                    "preview": {
                        "type": "primitive_composition",
                        "shapes": [
                            {
                                "kind": "box",
                                "role": "base",
                                "size": [90, 80, 6],
                                "position": [0, 0, 3],
                                "rotation": [0, 0, 0],
                            }
                        ],
                    },
                    "cad_intent": {
                        "object_type": "phone_stand",
                        "manufacturing_method": "3d_printing",
                        "important_features": ["angled support"],
                    },
                }
            ]
        }
        user_prompt = f"""
Project prompt:
{session.prompt}

Clarification questions and answers:
{clarification}

Generate exactly {option_count} distinct practical design options.
"""
        result = self.llm_provider.generate_json(
            DESIGN_OPTIONS_SYSTEM_PROMPT,
            user_prompt,
            schema_hint,
        )
        raw_options = result.get("options")
        if not isinstance(raw_options, list) or not raw_options:
            raise ApiError("AI_INVALID_DESIGN_OPTIONS", "AI did not return design options.", 502)

        options: list[DesignOption] = []
        for index, raw_option in enumerate(raw_options[:option_count]):
            if not isinstance(raw_option, dict):
                continue
            raw_option["id"] = str(raw_option.get("id") or f"option_{chr(97 + index)}")
            option = DesignOption(**raw_option)
            self._validate_preview(option)
            options.append(option)

        if not options:
            raise ApiError("AI_INVALID_DESIGN_OPTIONS", "AI returned no valid design options.", 502)

        now = iso_now()
        payload = {
            "project_id": project_id,
            "user_id": user_id,
            "status": "design_options_generated",
            "options": [option.model_dump() for option in options],
            "updated_at": now,
        }
        write_json(user_projects_root(user_id) / project_id / "prompts" / "design_options.json", payload)
        self.project_store.update_project(
            user_id,
            project_id,
            {"current_phase": "design_options_generated", "updated_at": now},
        )
        generation_log(user_id, project_id, "AI design options generated.")
        return options

    def select(
        self,
        user_id: str,
        project_id: str,
        option_id: str,
    ) -> SelectedDesignOptionSummary:
        self.project_store.get_project(user_id, project_id)
        options_path = user_projects_root(user_id) / project_id / "prompts" / "design_options.json"
        if not options_path.exists():
            raise ApiError("DESIGN_OPTIONS_NOT_FOUND", "Design options not found.", 404)

        data = read_json(options_path)
        options = data.get("options", [])
        selected = next((option for option in options if option.get("id") == option_id), None)
        if not selected:
            raise ApiError(
                "DESIGN_OPTION_NOT_FOUND",
                "Selected design option not found.",
                404,
                {"option_id": option_id},
            )

        now = iso_now()
        payload = {
            "project_id": project_id,
            "user_id": user_id,
            "status": "design_option_selected",
            "selected_option": selected,
            "updated_at": now,
        }
        write_json(user_projects_root(user_id) / project_id / "prompts" / "selected_option.json", payload)
        self.project_store.update_project(
            user_id,
            project_id,
            {"current_phase": "design_option_selected", "updated_at": now},
        )
        generation_log(user_id, project_id, f"Design option selected: {option_id}.")
        return SelectedDesignOptionSummary(id=selected["id"], name=selected["name"])

    def read_options(self, user_id: str, project_id: str) -> DesignOptionsReadResponse:
        self.project_store.get_project(user_id, project_id)
        project_root = user_projects_root(user_id) / project_id
        options_path = project_root / "prompts" / "design_options.json"
        selected_path = project_root / "prompts" / "selected_option.json"

        options: list[DesignOption] = []
        selected_option: DesignOption | None = None

        if options_path.exists():
            data = read_json(options_path)
            options = [DesignOption(**option) for option in data.get("options", [])]

        if selected_path.exists():
            selected_data = read_json(selected_path)
            selected_payload = selected_data.get("selected_option")
            if isinstance(selected_payload, dict):
                selected_option = DesignOption(**selected_payload)

        return DesignOptionsReadResponse(options=options, selected_option=selected_option)

    def _load_answered_clarification(self, user_id: str, project_id: str) -> dict:
        clarification_path = (
            user_projects_root(user_id) / project_id / "prompts" / "clarification_qa.json"
        )
        if not clarification_path.exists():
            raise ApiError(
                "CLARIFICATION_ANSWERS_MISSING",
                "Clarification answers are missing.",
                400,
            )
        data = read_json(clarification_path)
        if not data.get("answers"):
            raise ApiError(
                "CLARIFICATION_ANSWERS_MISSING",
                "Clarification answers are missing.",
                400,
            )
        return data

    def _validate_preview(self, option: DesignOption) -> None:
        if option.preview.type != "primitive_composition":
            raise ApiError("AI_INVALID_PREVIEW", "Preview type must be primitive_composition.", 502)
        for shape in option.preview.shapes:
            if shape.kind not in ALLOWED_PREVIEW_SHAPES:
                raise ApiError(
                    "AI_INVALID_PREVIEW",
                    f"Unsupported preview shape: {shape.kind}",
                    502,
                )
            if len(shape.size) != 3 or len(shape.position) != 3 or len(shape.rotation) != 3:
                raise ApiError(
                    "AI_INVALID_PREVIEW",
                    "Preview shapes must include size, position, and rotation triplets.",
                    502,
                )
