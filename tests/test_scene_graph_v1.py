"""
UniEraX Creator Engine — SceneGraph v1.0 Schema & Negative Invariant Tests (Week 1 Day 4)
"""

import copy
import pytest

from engines.reflow.scene_graph import SceneGraphValidationError, validate_scene_graph


def _valid_graphic_scene():
    return {
        "schemaVersion": "1.0.0",
        "id": "scn_graphic_01",
        "kind": "graphic",
        "brandVersionId": "bv_01",
        "canvas": {
            "width": 1080,
            "height": 1080,
            "aspectRatio": "1:1",
            "fps": 30,
            "durationMs": 0,
            "background": {"type": "solid", "value": "$dna.color.background"},
            "safeZonePreset": "square_clean",
        },
        "layers": [
            {
                "id": "grp_main",
                "type": "group",
                "role": "decorative",
                "priority": 1,
                "geometry": {"x": 64, "y": 64, "width": 952, "height": 952, "rotation": 0, "zIndex": 0},
            },
            {
                "id": "lyr_headline",
                "type": "text",
                "role": "headline",
                "priority": 1,
                "parentId": "grp_main",
                "geometry": {"x": 80, "y": 200, "width": 900, "height": 180, "rotation": 0, "zIndex": 1},
                "constraints": {"minFontSize": 28, "maxFontSize": 72, "maxLines": 3},
                "style": {"fill": "$dna.color.text_primary", "fontSize": 64, "lineHeight": 1.15},
                "content": {"text": "Ship faster with verified brand guardrails", "assetId": None},
            },
        ],
        "provenance": {
            "sourceTemplateId": "tpl_square_clean",
            "contentHash": "deadbeef1234",
            "qualityGateScore": 95,
        },
    }


def _valid_video_scene():
    return {
        "schemaVersion": "1.0.0",
        "id": "scn_video_01",
        "kind": "video_composition",
        "brandVersionId": "bv_01",
        "canvas": {
            "width": 1080,
            "height": 1920,
            "aspectRatio": "9:16",
            "fps": 30,
            "durationMs": 15000,
            "background": {"type": "solid", "value": "#101116"},
            "safeZonePreset": "tiktok_reels",
        },
        "layers": [
            {
                "id": "lyr_clip_1",
                "type": "video_clip",
                "role": "hero_media",
                "priority": 1,
                "geometry": {"x": 0, "y": 0, "width": 1080, "height": 1920, "rotation": 0, "zIndex": 0},
                "content": {
                    "assetId": "asset://media_clip_abc123",
                    "mediaStartMs": 1000,
                    "mediaEndMs": 10000,
                    "clipStartMs": 0,
                    "clipEndMs": 9000,
                },
            }
        ],
        "provenance": {"sourceTemplateId": "tpl_reels_01", "contentHash": "cafebabe9876"},
    }


def test_valid_graphic_and_video_scenes_pass():
    g = validate_scene_graph(_valid_graphic_scene())
    v = validate_scene_graph(_valid_video_scene())
    assert g.id == "scn_graphic_01"
    assert v.canvas.durationMs == 15000


def test_rejects_unsupported_schema_version():
    bad = _valid_graphic_scene()
    bad["schemaVersion"] = "2.0.0"
    with pytest.raises(SceneGraphValidationError):
        validate_scene_graph(bad)


def test_rejects_invalid_node_type():
    bad = _valid_graphic_scene()
    bad["layers"][1]["type"] = "3d_mesh_hologram"
    with pytest.raises(SceneGraphValidationError):
        validate_scene_graph(bad)


def test_rejects_invalid_canvas_and_layer_dimensions():
    bad_canvas = _valid_graphic_scene()
    bad_canvas["canvas"]["width"] = 0
    with pytest.raises(SceneGraphValidationError):
        validate_scene_graph(bad_canvas)

    bad_layer = _valid_graphic_scene()
    bad_layer["layers"][1]["geometry"]["height"] = -10
    with pytest.raises(SceneGraphValidationError):
        validate_scene_graph(bad_layer)


def test_rejects_duplicate_layer_ids():
    bad = _valid_graphic_scene()
    dup = copy.deepcopy(bad["layers"][1])
    bad["layers"].append(dup)
    with pytest.raises(SceneGraphValidationError):
        validate_scene_graph(bad)


@pytest.mark.parametrize(
    "bad_ref",
    [
        "",
        "../../etc/passwd",
        "/abs/path/video.mp4",
        "asset://bad/nested/id",
        "asset\\windows\\path",
    ],
)
def test_rejects_malformed_asset_references(bad_ref):
    bad = _valid_video_scene()
    bad["layers"][0]["content"]["assetId"] = bad_ref
    with pytest.raises(SceneGraphValidationError):
        validate_scene_graph(bad)


@pytest.mark.parametrize(
    "field,val",
    [
        ("rotation", 720.0),
        ("scaleX", 0.0),
        ("scaleY", -1.5),
        ("opacity", 1.5),
        ("zIndex", -1),
    ],
)
def test_rejects_invalid_transforms(field, val):
    bad = _valid_graphic_scene()
    bad["layers"][1]["geometry"][field] = val
    with pytest.raises(SceneGraphValidationError):
        validate_scene_graph(bad)


def test_rejects_circular_group_references():
    bad = _valid_graphic_scene()
    bad["layers"].append(
        {
            "id": "grp_b",
            "type": "group",
            "role": "decorative",
            "priority": 1,
            "parentId": "grp_main",
            "geometry": {"x": 0, "y": 0, "width": 100, "height": 100, "rotation": 0, "zIndex": 0},
        }
    )
    bad["layers"][0]["parentId"] = "grp_b"
    with pytest.raises(SceneGraphValidationError):
        validate_scene_graph(bad)


def test_rejects_invalid_timeline_values():
    bad_media_range = _valid_video_scene()
    bad_media_range["layers"][0]["content"]["mediaStartMs"] = 5000
    bad_media_range["layers"][0]["content"]["mediaEndMs"] = 2000
    with pytest.raises(SceneGraphValidationError):
        validate_scene_graph(bad_media_range)

    bad_clip_overflow = _valid_video_scene()
    bad_clip_overflow["layers"][0]["content"]["clipEndMs"] = 20000
    with pytest.raises(SceneGraphValidationError):
        validate_scene_graph(bad_clip_overflow)

    zero_dur_video = _valid_video_scene()
    zero_dur_video["canvas"]["durationMs"] = 0
    with pytest.raises(SceneGraphValidationError):
        validate_scene_graph(zero_dur_video)
