"""Flask application for the Kinesis Advantage360 SmartSet v-Drive Editor."""

from __future__ import annotations

import json
import shutil
import webbrowser
from datetime import datetime
from pathlib import Path
from threading import Timer

from flask import Flask, Response, jsonify, render_template, request

import config
from models.keyboard import (
    DISPLAY_LABELS,
    KEY_POSITIONS,
    LEFT_MODULE_BBOX,
    NON_PROGRAMMABLE,
    RIGHT_MODULE_BBOX,
    SVG_HEIGHT,
    SVG_WIDTH,
)
from models.layout import LAYER_NAMES, LayoutFile
from models.lighting import LED_FUNCTIONS, LED_POSITIONS, LAYER_FUNCTIONS, LightingFile
from models.karabiner import export_profile as export_karabiner_profile
from models.tokens import (
    ACTION_CATEGORIES,
    ActionToken,
    get_actions_by_category,
    lookup_action,
    lookup_position,
    search_actions,
)

app = Flask(__name__)
app.config["SECRET_KEY"] = "adv360-local-only"

# Session state
_custom_path: str | None = None


def _get_base_path() -> Path:
    return config.get_active_path(_custom_path)


# ---------------------------------------------------------------------------
# Template context helpers
# ---------------------------------------------------------------------------

@app.context_processor
def inject_globals() -> dict:
    """Inject common variables into all templates."""
    base_path = _get_base_path()
    vdrive = config.detect_vdrive()
    return {
        "vdrive_mounted": vdrive is not None,
        "active_path": str(base_path),
        "profiles": list(config.PROFILE_RANGE),
        "layer_names": LAYER_NAMES,
    }


# ---------------------------------------------------------------------------
# Routes — Pages
# ---------------------------------------------------------------------------

@app.route("/")
def dashboard() -> str:
    """Dashboard / home page with v-Drive status and profile overview."""
    base_path = _get_base_path()
    vdrive = config.detect_vdrive()

    profiles = []
    for profile_number in config.PROFILE_RANGE:
        layout_file = config.layout_path(base_path, profile_number)
        led_file = config.lighting_path(base_path, profile_number)
        profile_info = {
            "number": profile_number,
            "layout_exists": layout_file.exists(),
            "led_exists": led_file.exists(),
            "summary": None,
        }
        if layout_file.exists():
            layout = LayoutFile.from_file(layout_file)
            profile_info["summary"] = layout.get_profile_summary()
        profiles.append(profile_info)

    return render_template(
        "dashboard.html",
        vdrive_path=str(vdrive) if vdrive else None,
        profiles=profiles,
    )


@app.route("/editor/<int:profile_number>")
@app.route("/editor/<int:profile_number>/<layer_name>")
def layout_editor(profile_number: int, layer_name: str = "base") -> str:
    """Visual layout editor for a specific profile."""
    if profile_number not in config.PROFILE_RANGE:
        return "Invalid profile number", 404

    if layer_name not in LAYER_NAMES:
        layer_name = "base"

    base_path = _get_base_path()
    layout_file_path = config.layout_path(base_path, profile_number)

    layout = LayoutFile(filepath=layout_file_path)
    if layout_file_path.exists():
        layout.parse()

    # Build key assignment map for the current layer
    layer = layout.layers[layer_name]
    key_assignments: dict[str, dict] = {}
    for remap in layer.remaps:
        key_assignments[remap.position.lower()] = {
            "type": "remap",
            "action": remap.action,
            "tap_and_hold": None,
        }
        if remap.tap_and_hold:
            key_assignments[remap.position.lower()]["type"] = "taphold"
            key_assignments[remap.position.lower()]["tap_and_hold"] = {
                "delay": remap.tap_and_hold.delay,
                "hold_action": remap.tap_and_hold.hold_action,
            }

    for macro in layer.macros:
        key_assignments[macro.trigger.lower()] = {
            "type": "macro",
            "syntax": macro.to_syntax(),
            "token_count": macro.token_count,
        }

    # Layer summaries for tab badges
    layer_summaries = {}
    for name in LAYER_NAMES:
        current_layer = layout.layers[name]
        layer_summaries[name] = current_layer.customization_count

    return render_template(
        "layout_editor.html",
        profile_number=profile_number,
        layer_name=layer_name,
        layout=layout,
        key_assignments=key_assignments,
        key_assignments_json=json.dumps(key_assignments),
        key_positions=KEY_POSITIONS,
        display_labels=DISPLAY_LABELS,
        svg_width=SVG_WIDTH,
        svg_height=SVG_HEIGHT,
        non_programmable=NON_PROGRAMMABLE,
        left_module_bbox=LEFT_MODULE_BBOX,
        right_module_bbox=RIGHT_MODULE_BBOX,
        layer_summaries=layer_summaries,
        action_categories=ACTION_CATEGORIES,
        actions_by_category=get_actions_by_category(),
    )


@app.route("/lighting/<int:profile_number>")
def lighting_editor(profile_number: int) -> str:
    """LED / lighting editor for a specific profile."""
    if profile_number not in config.PROFILE_RANGE:
        return "Invalid profile number", 404

    base_path = _get_base_path()
    led_file_path = config.lighting_path(base_path, profile_number)

    lighting = LightingFile(filepath=led_file_path)
    if led_file_path.exists():
        lighting.parse()

    return render_template(
        "lighting_editor.html",
        profile_number=profile_number,
        lighting=lighting,
        led_positions=LED_POSITIONS,
        led_functions=LED_FUNCTIONS,
        layer_functions=LAYER_FUNCTIONS,
    )


# ---------------------------------------------------------------------------
# Routes — HTMX Partials
# ---------------------------------------------------------------------------

@app.route("/partials/key-detail/<int:profile_number>/<layer_name>/<position>")
def key_detail(profile_number: int, layer_name: str, position: str) -> str:
    """Return the key detail panel HTML for a selected key."""
    base_path = _get_base_path()
    layout_file_path = config.layout_path(base_path, profile_number)

    layout = LayoutFile(filepath=layout_file_path)
    if layout_file_path.exists():
        layout.parse()

    layer = layout.layers.get(layer_name)
    if not layer:
        return "Invalid layer", 404

    position_token = lookup_position(position)

    # Find current assignment
    current_remap = None
    current_macro = None
    for remap in layer.remaps:
        if remap.position.lower() == position.lower():
            current_remap = remap
            break
    for macro in layer.macros:
        if macro.trigger.lower() == position.lower():
            current_macro = macro
            break

    return render_template(
        "partials/key_detail.html",
        profile_number=profile_number,
        layer_name=layer_name,
        position=position,
        position_token=position_token,
        display_label=DISPLAY_LABELS.get(position, position),
        current_remap=current_remap,
        current_macro=current_macro,
        action_categories=ACTION_CATEGORIES,
        actions_by_category=get_actions_by_category(),
    )


@app.route("/partials/token-picker")
def token_picker() -> str:
    """Searchable action token picker."""
    query = request.args.get("q", "").strip()
    if query:
        results = search_actions(query)
        # Group results by category
        grouped: dict[str, list[ActionToken]] = {}
        for token in results:
            grouped.setdefault(token.category, []).append(token)
        return render_template(
            "components/token_picker.html",
            actions_by_category=grouped,
            action_categories=[cat for cat in ACTION_CATEGORIES if cat in grouped],
            search_query=query,
        )

    return render_template(
        "components/token_picker.html",
        actions_by_category=get_actions_by_category(),
        action_categories=ACTION_CATEGORIES,
        search_query="",
    )


# ---------------------------------------------------------------------------
# Routes — API
# ---------------------------------------------------------------------------

@app.route("/api/save-remap", methods=["POST"])
def save_remap() -> tuple:
    """Save a key remap."""
    data = request.json
    if not data:
        return jsonify({"error": "No data provided"}), 400

    profile_number = data.get("profile")
    layer_name = data.get("layer")
    position = data.get("position")
    action = data.get("action")
    tap_hold_delay = data.get("tap_hold_delay")
    tap_hold_action = data.get("tap_hold_action")

    if not all([profile_number, layer_name, position, action]):
        return jsonify({"error": "Missing required fields"}), 400

    base_path = _get_base_path()
    layout_file_path = config.layout_path(base_path, int(profile_number))

    layout = LayoutFile(filepath=layout_file_path)
    if layout_file_path.exists():
        layout.parse()

    layer = layout.layers[layer_name]

    # Remove existing remap for this position
    layer.remaps = [
        remap for remap in layer.remaps
        if remap.position.lower() != position.lower()
    ]
    # Remove existing macro for this position
    layer.macros = [
        macro for macro in layer.macros
        if macro.trigger.lower() != position.lower()
    ]

    # Create new remap
    from models.layout import Remap, TapAndHold
    tap_and_hold = None
    if tap_hold_delay and tap_hold_action:
        tap_and_hold = TapAndHold(
            delay=int(tap_hold_delay),
            hold_action=tap_hold_action,
        )

    new_remap = Remap(
        position=position,
        action=action,
        tap_and_hold=tap_and_hold,
    )
    layer.remaps.append(new_remap)

    # Backup and save
    _backup_before_save(layout_file_path)
    layout.save()

    return jsonify({"ok": True, "syntax": new_remap.to_syntax()})


@app.route("/api/save-macro", methods=["POST"])
def save_macro() -> tuple:
    """Save a macro."""
    data = request.json
    if not data:
        return jsonify({"error": "No data provided"}), 400

    profile_number = data.get("profile")
    layer_name = data.get("layer")
    position = data.get("position")
    steps = data.get("steps", [])
    co_triggers = data.get("co_triggers", [])
    speed = data.get("speed")
    multiplay = data.get("multiplay")

    if not all([profile_number, layer_name, position]):
        return jsonify({"error": "Missing required fields"}), 400

    base_path = _get_base_path()
    layout_file_path = config.layout_path(base_path, int(profile_number))

    layout = LayoutFile(filepath=layout_file_path)
    if layout_file_path.exists():
        layout.parse()

    layer = layout.layers[layer_name]

    # Remove existing assignments for this position
    layer.remaps = [
        remap for remap in layer.remaps
        if remap.position.lower() != position.lower()
    ]
    layer.macros = [
        macro for macro in layer.macros
        if macro.trigger.lower() != position.lower()
    ]

    # Create new macro
    from models.layout import Macro, MacroStep
    new_macro = Macro(
        trigger=position,
        co_triggers=co_triggers,
        speed=int(speed) if speed else None,
        multiplay=int(multiplay) if multiplay else None,
    )
    for step_data in steps:
        new_macro.steps.append(MacroStep(
            action=step_data["action"],
            step_type=step_data.get("type", "tap"),
        ))

    layer.macros.append(new_macro)

    _backup_before_save(layout_file_path)
    layout.save()

    return jsonify({"ok": True, "syntax": new_macro.to_syntax()})


@app.route("/api/delete-assignment", methods=["POST"])
def delete_assignment() -> tuple:
    """Remove a key assignment (reset to default)."""
    data = request.json
    if not data:
        return jsonify({"error": "No data provided"}), 400

    profile_number = data.get("profile")
    layer_name = data.get("layer")
    position = data.get("position")

    if not all([profile_number, layer_name, position]):
        return jsonify({"error": "Missing required fields"}), 400

    base_path = _get_base_path()
    layout_file_path = config.layout_path(base_path, int(profile_number))

    layout = LayoutFile(filepath=layout_file_path)
    if layout_file_path.exists():
        layout.parse()

    layer = layout.layers[layer_name]
    layer.remaps = [
        remap for remap in layer.remaps
        if remap.position.lower() != position.lower()
    ]
    layer.macros = [
        macro for macro in layer.macros
        if macro.trigger.lower() != position.lower()
    ]

    _backup_before_save(layout_file_path)
    layout.save()

    return jsonify({"ok": True})


@app.route("/api/save-lighting", methods=["POST"])
def save_lighting() -> tuple:
    """Save LED configuration."""
    data = request.json
    if not data:
        return jsonify({"error": "No data provided"}), 400

    profile_number = data.get("profile")
    entries = data.get("entries", [])

    if not profile_number:
        return jsonify({"error": "Missing profile number"}), 400

    base_path = _get_base_path()
    led_file_path = config.lighting_path(base_path, int(profile_number))

    lighting = LightingFile(filepath=led_file_path)

    from models.lighting import LEDConfig, LEDEntry
    for entry_data in entries:
        position = entry_data["position"]
        led_config = lighting.indicators[position]
        led_config.entries = []
        for line_data in entry_data["lines"]:
            led_config.entries.append(LEDEntry(
                position=position,
                function=line_data["function"],
                red=int(line_data["red"]),
                green=int(line_data["green"]),
                blue=int(line_data["blue"]),
            ))

    _backup_before_save(led_file_path)
    lighting.save()

    return jsonify({"ok": True})


@app.route("/api/search-tokens")
def search_tokens() -> tuple:
    """Search action tokens by query string."""
    query = request.args.get("q", "").strip()
    if not query:
        return jsonify([])

    results = search_actions(query)
    return jsonify([
        {
            "token": token.token,
            "name": token.name,
            "category": token.category,
            "is_modifier": token.is_modifier,
        }
        for token in results[:50]
    ])


@app.route("/api/set-path", methods=["POST"])
def set_path() -> tuple:
    """Set a custom working directory path."""
    global _custom_path
    data = request.json
    if not data:
        return jsonify({"error": "No data provided"}), 400

    path = data.get("path", "").strip()
    if path:
        resolved = Path(path)
        if not resolved.exists():
            return jsonify({"error": f"Path does not exist: {path}"}), 400
        _custom_path = path
    else:
        _custom_path = None

    return jsonify({"ok": True, "active_path": str(_get_base_path())})


@app.route("/api/backup", methods=["POST"])
def create_backup() -> tuple:
    """Create a timestamped backup of all config files."""
    base_path = _get_base_path()
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    backup_dir = config.BACKUP_DIR / timestamp

    backup_dir.mkdir(parents=True, exist_ok=True)

    copied_files = 0
    for subdir in ["layouts", "lighting"]:
        source_dir = base_path / subdir
        if source_dir.exists():
            dest_dir = backup_dir / subdir
            dest_dir.mkdir(parents=True, exist_ok=True)
            for file_path in source_dir.glob("*.txt"):
                shutil.copy2(file_path, dest_dir / file_path.name)
                copied_files += 1

    return jsonify({
        "ok": True,
        "backup_path": str(backup_dir),
        "files_copied": copied_files,
        "timestamp": timestamp,
    })


@app.route("/api/backups")
def list_backups() -> tuple:
    """List available backups."""
    if not config.BACKUP_DIR.exists():
        return jsonify([])

    backups = []
    for backup_dir in sorted(config.BACKUP_DIR.iterdir(), reverse=True):
        if backup_dir.is_dir():
            file_count = sum(1 for _ in backup_dir.rglob("*.txt"))
            backups.append({
                "name": backup_dir.name,
                "path": str(backup_dir),
                "file_count": file_count,
            })

    return jsonify(backups)


@app.route("/api/restore-backup", methods=["POST"])
def restore_backup() -> tuple:
    """Restore a backup to the active path."""
    data = request.json
    if not data:
        return jsonify({"error": "No data provided"}), 400

    backup_name = data.get("backup_name")
    if not backup_name:
        return jsonify({"error": "Missing backup name"}), 400

    backup_dir = config.BACKUP_DIR / backup_name
    if not backup_dir.exists():
        return jsonify({"error": f"Backup not found: {backup_name}"}), 404

    base_path = _get_base_path()

    # Create a pre-restore backup first
    _backup_before_save(base_path / "layouts" / "layout_1.txt")

    copied = 0
    for subdir in ["layouts", "lighting"]:
        source = backup_dir / subdir
        if source.exists():
            dest = base_path / subdir
            dest.mkdir(parents=True, exist_ok=True)
            for file_path in source.glob("*.txt"):
                shutil.copy2(file_path, dest / file_path.name)
                copied += 1

    return jsonify({"ok": True, "files_restored": copied})


@app.route("/api/export-karabiner/<int:profile_number>")
def export_karabiner(profile_number: int) -> tuple:
    """Export a profile as Karabiner-Elements complex_modifications JSON.

    Returns the JSON as a file download.
    """
    if profile_number not in config.PROFILE_RANGE:
        return jsonify({"error": "Invalid profile number"}), 404

    base_path = _get_base_path()
    layout_file_path = config.layout_path(base_path, profile_number)

    layout = LayoutFile(filepath=layout_file_path)
    if layout_file_path.exists():
        layout.parse()

    result = export_karabiner_profile(layout, profile_number)

    response_data = json.dumps(result.json_data, indent=2)
    filename = f"adv360-profile-{profile_number}.json"

    return Response(
        response_data,
        mimetype="application/json",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@app.route("/api/export-karabiner/<int:profile_number>/preview")
def export_karabiner_preview(profile_number: int) -> tuple:
    """Preview the Karabiner export with warnings and stats."""
    if profile_number not in config.PROFILE_RANGE:
        return jsonify({"error": "Invalid profile number"}), 404

    base_path = _get_base_path()
    layout_file_path = config.layout_path(base_path, profile_number)

    layout = LayoutFile(filepath=layout_file_path)
    if layout_file_path.exists():
        layout.parse()

    result = export_karabiner_profile(layout, profile_number)

    return jsonify({
        "ok": True,
        "remap_count": result.remap_count,
        "macro_count": result.macro_count,
        "skipped_count": result.skipped_count,
        "rule_count": len(result.json_data["rules"]),
        "warnings": [
            {"position": warning.position, "message": warning.message}
            for warning in result.warnings
        ],
        "json": result.json_data,
    })


@app.route("/api/install-karabiner/<int:profile_number>", methods=["POST"])
def install_karabiner(profile_number: int) -> tuple:
    """Export and install directly to Karabiner-Elements complex_modifications dir."""
    if profile_number not in config.PROFILE_RANGE:
        return jsonify({"error": "Invalid profile number"}), 404

    karabiner_dir = Path.home() / ".config" / "karabiner" / "assets" / "complex_modifications"
    if not karabiner_dir.exists():
        return jsonify({
            "error": "Karabiner-Elements complex_modifications directory not found. "
                     "Is Karabiner-Elements installed?",
        }), 404

    base_path = _get_base_path()
    layout_file_path = config.layout_path(base_path, profile_number)

    layout = LayoutFile(filepath=layout_file_path)
    if layout_file_path.exists():
        layout.parse()

    result = export_karabiner_profile(layout, profile_number)

    filename = f"adv360-profile-{profile_number}.json"
    output_path = karabiner_dir / filename
    output_path.write_text(json.dumps(result.json_data, indent=2), encoding="utf-8")

    return jsonify({
        "ok": True,
        "path": str(output_path),
        "remap_count": result.remap_count,
        "macro_count": result.macro_count,
        "skipped_count": result.skipped_count,
        "warnings": [
            {"position": warning.position, "message": warning.message}
            for warning in result.warnings
        ],
    })


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _backup_before_save(file_path: Path) -> None:
    """Create an automatic backup before overwriting a file."""
    if not file_path.exists():
        return

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    auto_backup_dir = config.BACKUP_DIR / "auto" / timestamp
    auto_backup_dir.mkdir(parents=True, exist_ok=True)

    # Determine relative path structure
    relative = file_path.name
    parent_name = file_path.parent.name
    dest_dir = auto_backup_dir / parent_name
    dest_dir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(file_path, dest_dir / relative)


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------

def open_browser() -> None:
    """Open the app in the default browser after a short delay."""
    webbrowser.open(f"http://{config.HOST}:{config.PORT}")


if __name__ == "__main__":
    Timer(1.0, open_browser).start()
    print(f"\n  ADV360 Editor running at http://{config.HOST}:{config.PORT}\n")
    app.run(host=config.HOST, port=config.PORT, debug=config.DEBUG)
