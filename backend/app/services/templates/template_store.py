from app.core.errors import ApiError
from app.models.template import Template


TEMPLATES: list[Template] = [
    Template(
        id="phone_stand",
        name="Phone Stand",
        category="daily_mechanical",
        description="A simple desktop phone stand with optional cable slot.",
        starter_prompt="Create a desktop phone stand with a stable base, angled back support, front lip, rounded edges, and optional cable slot.",
        default_parameters={
            "width_mm": 75,
            "height_mm": 120,
            "depth_mm": 90,
            "thickness_mm": 6,
            "tilt_angle_deg": 15,
        },
        supported_exports=["STEP", "STL"],
    ),
    Template(
        id="laptop_stand",
        name="Laptop Stand",
        category="workspace",
        description="A raised laptop stand with a stable platform and ventilation slots.",
        starter_prompt="Create a raised laptop stand with a stable angled platform, ventilation slots, front retaining lip, and rounded edges.",
        default_parameters={"width_mm": 260, "depth_mm": 220, "height_mm": 90, "thickness_mm": 8},
        supported_exports=["STEP", "STL"],
    ),
    Template(
        id="wall_hook",
        name="Wall Hook",
        category="utility",
        description="A wall-mounted hook with screw holes and rounded load-bearing geometry.",
        starter_prompt="Create a wall-mounted hook with two countersunk screw holes, a curved hook profile, rounded edges, and enough thickness for strength.",
        default_parameters={"width_mm": 35, "height_mm": 80, "depth_mm": 45, "thickness_mm": 6},
        supported_exports=["STEP", "STL"],
    ),
    Template(
        id="cable_holder",
        name="Cable Holder",
        category="utility",
        description="A compact clip for routing desk cables.",
        starter_prompt="Create a compact desk cable holder with a base, rounded cable channels, and adhesive mounting surface.",
        default_parameters={"width_mm": 60, "depth_mm": 28, "height_mm": 18, "slot_count": 3},
        supported_exports=["STEP", "STL"],
    ),
    Template(
        id="l_bracket",
        name="L-Bracket",
        category="mechanical",
        description="A right-angle bracket with mounting holes.",
        starter_prompt="Create an L-bracket with equal legs, mounting holes on each face, filleted outside edges, and chamfered hole edges.",
        default_parameters={"leg_length_mm": 60, "width_mm": 30, "thickness_mm": 5, "hole_diameter_mm": 5},
        supported_exports=["STEP", "STL"],
    ),
    Template(
        id="shelf_support",
        name="Shelf Support",
        category="mechanical",
        description="A triangular shelf support bracket with mounting holes.",
        starter_prompt="Create a triangular shelf support bracket with wall and shelf mounting holes, rounded corners, and a reinforcing rib.",
        default_parameters={"height_mm": 120, "depth_mm": 140, "width_mm": 28, "thickness_mm": 6},
        supported_exports=["STEP", "STL"],
    ),
    Template(
        id="clamp",
        name="Clamp",
        category="mechanical",
        description="A simple C-style clamp body placeholder for later parametric refinement.",
        starter_prompt="Create a simple C-style clamp body with rounded jaws, a screw clearance hole, and thick reinforced frame.",
        default_parameters={"opening_mm": 40, "depth_mm": 65, "thickness_mm": 10},
        supported_exports=["STEP", "STL"],
    ),
    Template(
        id="electronics_enclosure",
        name="Electronics Enclosure",
        category="electronics",
        description="A rectangular electronics enclosure with lid and mounting bosses.",
        starter_prompt="Create a rectangular electronics enclosure with wall thickness, removable lid, screw bosses, rounded corners, and cable opening.",
        default_parameters={"width_mm": 100, "depth_mm": 70, "height_mm": 35, "wall_thickness_mm": 2.5},
        supported_exports=["STEP", "STL"],
    ),
    Template(
        id="desk_organizer",
        name="Desk Organizer",
        category="workspace",
        description="A multi-compartment desk organizer.",
        starter_prompt="Create a desk organizer with multiple compartments, rounded internal corners, stable base, and varied pocket sizes.",
        default_parameters={"width_mm": 180, "depth_mm": 90, "height_mm": 70, "wall_thickness_mm": 3},
        supported_exports=["STEP", "STL"],
    ),
    Template(
        id="pen_stand",
        name="Pen Stand",
        category="workspace",
        description="A simple pen stand cup with shell thickness.",
        starter_prompt="Create a cylindrical pen stand with a stable base, hollow interior, rounded rim, and optional divider.",
        default_parameters={"diameter_mm": 75, "height_mm": 105, "wall_thickness_mm": 3},
        supported_exports=["STEP", "STL"],
    ),
]


class TemplateStore:
    def list_templates(self) -> list[Template]:
        return TEMPLATES

    def get_template(self, template_id: str) -> Template:
        for template in TEMPLATES:
            if template.id == template_id:
                return template
        raise ApiError(
            code="TEMPLATE_NOT_FOUND",
            message="Template not found.",
            status_code=404,
            details={"template_id": template_id},
        )
