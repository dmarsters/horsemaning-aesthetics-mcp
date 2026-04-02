"""
Horsemaning Aesthetics MCP Server

Provides deterministic aesthetic enhancement for horsemaning photography —
the 1920s novelty trick where two subjects collaborate to create the illusion
of a decapitated figure. Maps a 5D parameter space (illusion_fidelity,
tonal_register, period_authenticity, theatrical_energy, spatial_complexity)
to explicit geometric composition specifications for image generation.

Architecture: Three-layer olog pattern
  Layer 1 - Deterministic taxonomy (concealment, placement, pose, framing)
  Layer 2 - Compositional mapping (5D coordinates → geometric specs)
  Layer 3 - Creative synthesis (prompt generation from mapped parameters)
"""

from fastmcp import FastMCP
from pydantic import BaseModel, Field, ConfigDict, field_validator
from typing import Optional, List, Dict, Any
from enum import Enum
import json
import math
import numpy as np

mcp = FastMCP("horsemaning_aesthetics_mcp")

# ═══════════════════════════════════════════════════════════════════
# DOMAIN TAXONOMY — Layer 1: Deterministic Mappings
# ═══════════════════════════════════════════════════════════════════

CONCEALMENT_ARCHITECTURES = {
    "horizontal_divider": {
        "name": "Horizontal Divider",
        "description": "Body concealed behind horizontal surface — table, counter, bench, low wall",
        "keywords": ["table", "counter", "bench", "ledge", "low wall", "railing"],
        "geometric_spec": "Dividing plane at torso height, perpendicular to camera axis",
        "illusion_strength": 0.8,
        "spatial_complexity": 0.3,
        "examples": ["body seated behind dining table", "torso hidden by kitchen counter"]
    },
    "vertical_divider": {
        "name": "Vertical Divider",
        "description": "Body concealed behind vertical surface — wall edge, door frame, column",
        "keywords": ["wall", "doorway", "column", "pillar", "curtain", "screen"],
        "geometric_spec": "Dividing plane parallel to camera axis, bisecting frame laterally",
        "illusion_strength": 0.7,
        "spatial_complexity": 0.4,
        "examples": ["body behind door frame with head on adjacent table", "wall bisecting frame"]
    },
    "furniture_ensemble": {
        "name": "Furniture Ensemble",
        "description": "Multiple furniture pieces creating concealment pocket — armchair back, sofa arm, stacked objects",
        "keywords": ["armchair", "sofa", "couch", "wingback", "ottoman", "cushions"],
        "geometric_spec": "Irregular concealment volume formed by furniture geometry, camera angle exploits gaps",
        "illusion_strength": 0.9,
        "spatial_complexity": 0.6,
        "examples": ["body draped over wingback chair hiding head", "sofa arm concealing neck junction"]
    },
    "architectural_niche": {
        "name": "Architectural Niche",
        "description": "Built environment features — alcoves, window frames, staircases, balustrades",
        "keywords": ["alcove", "window", "staircase", "balustrade", "archway", "niche"],
        "geometric_spec": "Architectural frame creates natural visual break at neck/shoulder line",
        "illusion_strength": 0.85,
        "spatial_complexity": 0.7,
        "examples": ["head visible through window while body sits below sill", "staircase railing at neck height"]
    },
    "ground_plane": {
        "name": "Ground Plane",
        "description": "Subjects on ground — lying in grass, on floor, using terrain elevation changes",
        "keywords": ["grass", "floor", "ground", "hill", "slope", "terrain"],
        "geometric_spec": "Camera at low angle, ground surface provides concealment plane",
        "illusion_strength": 0.6,
        "spatial_complexity": 0.2,
        "examples": ["body lying with head hidden behind small hill", "floor-level with head on separate cushion"]
    },
    "layered_depth": {
        "name": "Layered Depth Planes",
        "description": "Multiple depth planes exploited — foreground object, midground body, background head placement",
        "keywords": ["depth", "layers", "foreground", "background", "parallax", "planes"],
        "geometric_spec": "Three or more depth planes with concealment at depth transitions, camera exploits parallax",
        "illusion_strength": 0.75,
        "spatial_complexity": 0.9,
        "examples": ["head on far shelf, body at mid-distance, foreground object masks junction"]
    }
}

HEAD_PLACEMENTS = {
    "resting_on_surface": {
        "name": "Resting on Surface",
        "description": "Head placed casually on table, shelf, mantle, or ledge as if set down",
        "keywords": ["resting", "placed", "sitting", "perched"],
        "geometric_spec": "Head center of mass supported by horizontal surface, chin tilted 10-25° from horizontal",
        "tonal_range": [0.0, 0.5],
        "classic_factor": 0.9
    },
    "carried_presentation": {
        "name": "Carried/Presented",
        "description": "Head appears to be held or carried by the 'headless' body or a third participant",
        "keywords": ["held", "carried", "presented", "offered", "displaying"],
        "geometric_spec": "Head elevated at arm's length, positioned 30-60cm from body torso, hands framing skull",
        "tonal_range": [0.3, 0.8],
        "classic_factor": 0.7
    },
    "platter_serving": {
        "name": "Platter/Serving",
        "description": "Head on a platter, tray, or dish — Salome/John the Baptist reference",
        "keywords": ["platter", "tray", "serving", "dish", "salome"],
        "geometric_spec": "Head centered on circular or oval surface, platter held at 0-15° tilt, rim framing face",
        "tonal_range": [0.5, 1.0],
        "classic_factor": 0.8
    },
    "suspended_above": {
        "name": "Suspended Above",
        "description": "Head appears to float or hang above the body — chandelier, hook, shelf overhead",
        "keywords": ["floating", "hanging", "suspended", "overhead", "levitating"],
        "geometric_spec": "Head positioned 40-80cm above body's neck stump, vertical alignment within 15° of body centerline",
        "tonal_range": [0.4, 0.9],
        "classic_factor": 0.5
    },
    "tucked_under_arm": {
        "name": "Tucked Under Arm",
        "description": "Head tucked under the body's arm like a parcel — Headless Horseman canonical pose",
        "keywords": ["tucked", "under arm", "horseman", "carrying", "cradled"],
        "geometric_spec": "Head pressed against body's lateral torso at hip height, arm draped over crown, 45° face rotation",
        "tonal_range": [0.2, 0.7],
        "classic_factor": 1.0
    },
    "ground_adjacent": {
        "name": "Ground Adjacent",
        "description": "Head at ground level near body — rolled away effect, resting in grass or on floor",
        "keywords": ["ground", "floor", "rolled", "fallen", "grass"],
        "geometric_spec": "Head at ground plane, 20-50cm lateral offset from body's vertical axis, cheek or temple contact with surface",
        "tonal_range": [0.3, 0.9],
        "classic_factor": 0.6
    }
}

BODY_POSES = {
    "seated_casual": {
        "name": "Seated Casual",
        "description": "Body seated naturally as if unaware of missing head — reading, having tea, relaxed",
        "keywords": ["seated", "sitting", "relaxed", "casual", "reading", "tea"],
        "geometric_spec": "Torso at 80-100° from horizontal, shoulders level, arms in natural resting or activity position",
        "theatrical_energy": 0.2,
        "period_associations": ["1920s parlor", "drawing room", "garden chair"]
    },
    "standing_formal": {
        "name": "Standing Formal",
        "description": "Body standing upright in formal pose — hands clasped, at attention, dignified",
        "keywords": ["standing", "formal", "upright", "dignified", "attention"],
        "geometric_spec": "Torso vertical within 5° of plumb, shoulders squared to camera, weight evenly distributed",
        "theatrical_energy": 0.4,
        "period_associations": ["portrait studio", "foyer", "garden party"]
    },
    "dramatic_gesture": {
        "name": "Dramatic Gesture",
        "description": "Body in theatrical pose — arms outstretched, reaching, swooning, melodramatic",
        "keywords": ["dramatic", "theatrical", "reaching", "swooning", "outstretched"],
        "geometric_spec": "Torso at 15-45° lean from vertical, one or both arms extended beyond shoulder width, dynamic weight shift",
        "theatrical_energy": 0.8,
        "period_associations": ["stage", "gothic", "expressionist"]
    },
    "reclining_languid": {
        "name": "Reclining Languid",
        "description": "Body reclined on chaise, bed, or floor — relaxed decadence, pre-Raphaelite echo",
        "keywords": ["reclining", "languid", "lounging", "chaise", "draped"],
        "geometric_spec": "Torso at 20-50° from horizontal, limbs arranged asymmetrically, one arm trailing",
        "theatrical_energy": 0.3,
        "period_associations": ["boudoir", "opium den", "artist's studio"]
    },
    "active_motion": {
        "name": "Active Motion",
        "description": "Body caught mid-action — walking, dancing, reaching for something, playing sport",
        "keywords": ["walking", "dancing", "reaching", "active", "motion", "sport"],
        "geometric_spec": "Torso with 10-30° forward lean, one leg advanced, arms in counterbalance, implied momentum vector",
        "theatrical_energy": 0.9,
        "period_associations": ["garden", "ballroom", "street scene"]
    },
    "contemplative_seated": {
        "name": "Contemplative Seated",
        "description": "Body in thinker pose — chin-rest gesture pointing at empty neck, philosophical irony",
        "keywords": ["thinking", "contemplative", "chin rest", "philosophical", "ironic"],
        "geometric_spec": "Torso at 70-85° forward lean, one elbow on knee or table, hand raised toward neck terminus",
        "theatrical_energy": 0.5,
        "period_associations": ["library", "study", "cafe"]
    }
}

CAMERA_FRAMINGS = {
    "medium_classic": {
        "name": "Medium Shot Classic",
        "description": "Standard medium framing — both head and body visible with comfortable margins",
        "geometric_spec": "Camera at subject chest height, 2-3m distance, both elements within central 70% of frame",
        "focal_length_equiv": "50mm",
        "optimal_for": ["horizontal_divider", "furniture_ensemble"]
    },
    "wide_establishing": {
        "name": "Wide Establishing",
        "description": "Wide shot showing full environment — emphasizes architectural staging",
        "geometric_spec": "Camera at standing eye height, 4-6m distance, subjects occupy 30-50% of frame, environment context visible",
        "focal_length_equiv": "28-35mm",
        "optimal_for": ["architectural_niche", "layered_depth"]
    },
    "low_angle_heroic": {
        "name": "Low Angle Heroic",
        "description": "Camera below subject — adds dramatic grandeur, emphasizes body's headless silhouette",
        "geometric_spec": "Camera 30-60cm below subject waist height, 15-30° upward tilt, body dominates upper frame",
        "focal_length_equiv": "35mm",
        "optimal_for": ["standing_formal", "dramatic_gesture"]
    },
    "overhead_tableau": {
        "name": "Overhead Tableau",
        "description": "Bird's eye or high angle — bodies arranged as compositional elements, map-like staging",
        "geometric_spec": "Camera 2-4m above subjects, 60-90° downward angle, subjects arranged as graphic elements on ground plane",
        "focal_length_equiv": "35-50mm",
        "optimal_for": ["ground_plane", "reclining_languid"]
    },
    "tight_junction": {
        "name": "Tight Junction Close-up",
        "description": "Close framing on the neck/concealment boundary — maximizes illusion scrutiny",
        "geometric_spec": "Camera at neck height, 0.5-1.5m distance, concealment boundary centered, shallow depth of field",
        "focal_length_equiv": "85-135mm",
        "optimal_for": ["furniture_ensemble", "horizontal_divider"]
    },
    "dutch_angle_uncanny": {
        "name": "Dutch Angle Uncanny",
        "description": "Tilted camera — adds disorientation, enhances surreal quality of dismemberment illusion",
        "geometric_spec": "Camera rotated 15-30° from horizontal, subject off-center, horizon line diagonal through frame",
        "focal_length_equiv": "35-50mm",
        "optimal_for": ["dramatic_gesture", "suspended_above"]
    }
}

PERIOD_AESTHETICS = {
    "authentic_1920s": {
        "name": "Authentic 1920s",
        "description": "Period-accurate recreation — sepia/silver gelatin tones, period dress, formal staging",
        "keywords": ["sepia", "vintage", "flapper", "art deco", "silver gelatin", "1920s"],
        "visual_treatment": "Sepia-toned or silver gelatin monochrome, soft vignette, period clothing and hairstyles, formal interior or manicured garden setting",
        "coordinates": {"period_authenticity": 1.0},
        "texture_spec": "Fine grain emulsion texture, slight edge softness, tonal range compressed to mid-grays"
    },
    "victorian_precursor": {
        "name": "Victorian Precursor",
        "description": "Pre-1920s spirit photography aesthetic — longer exposures, ghostly quality",
        "keywords": ["victorian", "spirit photography", "ghostly", "daguerreotype", "ethereal"],
        "visual_treatment": "Albumen print or wet plate collodion aesthetic, deep blacks, ethereal blur on moving elements, heavy draping and dark backgrounds",
        "coordinates": {"period_authenticity": 0.9, "tonal_register": 0.7},
        "texture_spec": "Plate imperfections, chemical staining artifacts, sharp center with rapid edge falloff"
    },
    "mid_century_humor": {
        "name": "Mid-Century Humor",
        "description": "1940s-60s snapshot aesthetic — Kodachrome warmth, suburban settings, family album feel",
        "keywords": ["kodachrome", "snapshot", "suburban", "family", "color", "postwar"],
        "visual_treatment": "Warm saturated color with slight cyan shadows, snapshot composition, casual domestic setting, vacation or holiday context",
        "coordinates": {"period_authenticity": 0.6, "tonal_register": 0.2},
        "texture_spec": "Kodachrome color rendering, slight magenta shift in highlights, crisp fine grain"
    },
    "contemporary_crisp": {
        "name": "Contemporary Crisp",
        "description": "Modern digital recreation — clean, sharp, high production value",
        "keywords": ["modern", "digital", "clean", "sharp", "high-res", "contemporary"],
        "visual_treatment": "Full color, high dynamic range, sharp focus throughout, modern clothing, contemporary architecture or interior",
        "coordinates": {"period_authenticity": 0.0},
        "texture_spec": "Clean digital rendering, no film grain, full tonal range, neutral color science"
    },
    "gothic_revival": {
        "name": "Gothic Revival",
        "description": "Dark romantic aesthetic — candlelight, stone, dramatic shadows, literary horror",
        "keywords": ["gothic", "dark", "candlelight", "horror", "romantic", "shadows"],
        "visual_treatment": "High contrast chiaroscuro, warm candle/firelight, deep shadow pools, stone or wood architecture, dramatic textiles",
        "coordinates": {"period_authenticity": 0.5, "tonal_register": 0.9},
        "texture_spec": "Heavy grain or painterly texture, crushed blacks, warm highlight bias, atmospheric haze"
    },
    "surrealist_art": {
        "name": "Surrealist Art",
        "description": "Fine art surrealism — Magritte/Dali influence, impossible spaces, dream logic",
        "keywords": ["surrealist", "magritte", "impossible", "dreamlike", "uncanny", "art"],
        "visual_treatment": "Hyperreal rendering of impossible scene, clean precise technique, neutral or slightly cool palette, ambiguous scale and space",
        "coordinates": {"period_authenticity": 0.3, "tonal_register": 0.6, "spatial_complexity": 0.8},
        "texture_spec": "Smooth matte finish, precise edges, minimal grain, even illumination suggesting studio or overcast"
    }
}

# ═══════════════════════════════════════════════════════════════════
# CANONICAL VISUAL TYPES — Pre-composed 5D coordinate presets
# ═══════════════════════════════════════════════════════════════════

VISUAL_TYPES = {
    "parlor_prank": {
        "name": "Parlor Prank",
        "description": "Classic 1920s horsemaning — two friends in a drawing room, head on side table, body in wingback chair",
        "coordinates": {
            "illusion_fidelity": 0.8,
            "tonal_register": 0.2,
            "period_authenticity": 0.9,
            "theatrical_energy": 0.2,
            "spatial_complexity": 0.4
        },
        "default_concealment": "furniture_ensemble",
        "default_head_placement": "resting_on_surface",
        "default_body_pose": "seated_casual",
        "default_camera": "medium_classic",
        "default_period": "authentic_1920s",
        "keywords": ["classic", "parlor", "1920s", "friends", "casual", "drawing room"]
    },
    "gothic_tableau": {
        "name": "Gothic Tableau",
        "description": "Dark romantic staging — candlelit stone hall, head on platter, body in dramatic gesture",
        "coordinates": {
            "illusion_fidelity": 0.7,
            "tonal_register": 0.9,
            "period_authenticity": 0.5,
            "theatrical_energy": 0.8,
            "spatial_complexity": 0.7
        },
        "default_concealment": "architectural_niche",
        "default_head_placement": "platter_serving",
        "default_body_pose": "dramatic_gesture",
        "default_camera": "low_angle_heroic",
        "default_period": "gothic_revival",
        "keywords": ["gothic", "dark", "theatrical", "platter", "dramatic", "candlelight"]
    },
    "garden_party_gag": {
        "name": "Garden Party Gag",
        "description": "Lighthearted outdoor staging — hedge or garden wall concealment, sunny, social context",
        "coordinates": {
            "illusion_fidelity": 0.6,
            "tonal_register": 0.1,
            "period_authenticity": 0.7,
            "theatrical_energy": 0.3,
            "spatial_complexity": 0.3
        },
        "default_concealment": "horizontal_divider",
        "default_head_placement": "resting_on_surface",
        "default_body_pose": "standing_formal",
        "default_camera": "wide_establishing",
        "default_period": "authentic_1920s",
        "keywords": ["garden", "outdoor", "sunny", "party", "hedge", "playful"]
    },
    "headless_horseman": {
        "name": "Headless Horseman",
        "description": "Washington Irving canonical — head tucked under arm, dramatic stance, nocturnal mood",
        "coordinates": {
            "illusion_fidelity": 0.9,
            "tonal_register": 0.8,
            "period_authenticity": 0.4,
            "theatrical_energy": 0.9,
            "spatial_complexity": 0.5
        },
        "default_concealment": "vertical_divider",
        "default_head_placement": "tucked_under_arm",
        "default_body_pose": "dramatic_gesture",
        "default_camera": "low_angle_heroic",
        "default_period": "gothic_revival",
        "keywords": ["horseman", "Irving", "tucked", "nocturnal", "dramatic", "iconic"]
    },
    "surreal_dislocation": {
        "name": "Surreal Dislocation",
        "description": "Fine art approach — impossible spatial relationships, clean technique, uncanny calm",
        "coordinates": {
            "illusion_fidelity": 0.5,
            "tonal_register": 0.6,
            "period_authenticity": 0.2,
            "theatrical_energy": 0.3,
            "spatial_complexity": 0.9
        },
        "default_concealment": "layered_depth",
        "default_head_placement": "suspended_above",
        "default_body_pose": "contemplative_seated",
        "default_camera": "dutch_angle_uncanny",
        "default_period": "surrealist_art",
        "keywords": ["surreal", "art", "impossible", "uncanny", "calm", "dislocation"]
    },
    "snapshot_hijinks": {
        "name": "Snapshot Hijinks",
        "description": "Casual mid-century recreation — family vacation energy, Kodachrome warmth, spontaneous feel",
        "coordinates": {
            "illusion_fidelity": 0.4,
            "tonal_register": 0.05,
            "period_authenticity": 0.6,
            "theatrical_energy": 0.5,
            "spatial_complexity": 0.2
        },
        "default_concealment": "ground_plane",
        "default_head_placement": "ground_adjacent",
        "default_body_pose": "active_motion",
        "default_camera": "medium_classic",
        "default_period": "mid_century_humor",
        "keywords": ["snapshot", "family", "vacation", "casual", "fun", "kodachrome"]
    },
    "spirit_photograph": {
        "name": "Spirit Photograph",
        "description": "Victorian séance aesthetic — ghostly double exposure feel, ethereal head floating above body",
        "coordinates": {
            "illusion_fidelity": 0.6,
            "tonal_register": 0.7,
            "period_authenticity": 0.85,
            "theatrical_energy": 0.4,
            "spatial_complexity": 0.6
        },
        "default_concealment": "layered_depth",
        "default_head_placement": "suspended_above",
        "default_body_pose": "contemplative_seated",
        "default_camera": "medium_classic",
        "default_period": "victorian_precursor",
        "keywords": ["spirit", "ghostly", "victorian", "séance", "ethereal", "floating"]
    },
    "architectural_impossibility": {
        "name": "Architectural Impossibility",
        "description": "Exploiting complex architecture — head visible through window, body seated inside, multiple depth planes",
        "coordinates": {
            "illusion_fidelity": 0.85,
            "tonal_register": 0.4,
            "period_authenticity": 0.3,
            "theatrical_energy": 0.2,
            "spatial_complexity": 1.0
        },
        "default_concealment": "architectural_niche",
        "default_head_placement": "resting_on_surface",
        "default_body_pose": "seated_casual",
        "default_camera": "wide_establishing",
        "default_period": "contemporary_crisp",
        "keywords": ["architecture", "window", "impossible", "complex", "spatial", "clever"]
    }
}

# ═══════════════════════════════════════════════════════════════════
# COORDINATE UTILITIES — Layer 2: Compositional Mapping
# ═══════════════════════════════════════════════════════════════════

COORDINATE_AXES = [
    "illusion_fidelity",
    "tonal_register",
    "period_authenticity",
    "theatrical_energy",
    "spatial_complexity"
]


def _clamp(v: float, lo: float = 0.0, hi: float = 1.0) -> float:
    return max(lo, min(hi, v))


def _interpolate_coords(
    start: Dict[str, float],
    end: Dict[str, float],
    t: float
) -> Dict[str, float]:
    """Smooth interpolation between two 5D coordinate states."""
    t = _clamp(t)
    # Smoothstep for organic transitions
    t_smooth = t * t * (3 - 2 * t)
    return {
        axis: round(_clamp(start.get(axis, 0.5) + (end.get(axis, 0.5) - start.get(axis, 0.5)) * t_smooth), 4)
        for axis in COORDINATE_AXES
    }


def _euclidean_distance(a: Dict[str, float], b: Dict[str, float]) -> float:
    """5D Euclidean distance between coordinate states."""
    return math.sqrt(sum(
        (a.get(ax, 0.5) - b.get(ax, 0.5)) ** 2
        for ax in COORDINATE_AXES
    ))


def _nearest_visual_type(coords: Dict[str, float]) -> str:
    """Find the visual type nearest to given coordinates."""
    best_key = None
    best_dist = float("inf")
    for key, vt in VISUAL_TYPES.items():
        d = _euclidean_distance(coords, vt["coordinates"])
        if d < best_dist:
            best_dist = d
            best_key = key
    return best_key


def _select_taxonomy_element(
    taxonomy: Dict[str, Any],
    coords: Dict[str, float],
    scoring_fn
) -> str:
    """Select best taxonomy element for given coordinates using a scoring function."""
    best_key = None
    best_score = -float("inf")
    for key, entry in taxonomy.items():
        score = scoring_fn(entry, coords)
        if score > best_score:
            best_score = score
            best_key = key
    return best_key


def _select_concealment(coords: Dict[str, float]) -> str:
    def score(entry, c):
        fidelity_match = 1.0 - abs(entry["illusion_strength"] - c.get("illusion_fidelity", 0.5))
        complexity_match = 1.0 - abs(entry["spatial_complexity"] - c.get("spatial_complexity", 0.5))
        return fidelity_match * 0.6 + complexity_match * 0.4
    return _select_taxonomy_element(CONCEALMENT_ARCHITECTURES, coords, score)


def _select_head_placement(coords: Dict[str, float]) -> str:
    def score(entry, c):
        tone = c.get("tonal_register", 0.5)
        lo, hi = entry["tonal_range"]
        if lo <= tone <= hi:
            range_fit = 1.0 - abs(tone - (lo + hi) / 2) / ((hi - lo) / 2 + 0.001)
        else:
            range_fit = 0.0
        return range_fit * 0.7 + entry["classic_factor"] * c.get("period_authenticity", 0.5) * 0.3
    return _select_taxonomy_element(HEAD_PLACEMENTS, coords, score)


def _select_body_pose(coords: Dict[str, float]) -> str:
    def score(entry, c):
        energy_match = 1.0 - abs(entry["theatrical_energy"] - c.get("theatrical_energy", 0.5))
        return energy_match
    return _select_taxonomy_element(BODY_POSES, coords, score)


def _select_camera(coords: Dict[str, float], concealment_key: str, pose_key: str) -> str:
    """Select camera framing optimal for the chosen concealment and pose."""
    best_key = None
    best_score = -float("inf")
    for key, cam in CAMERA_FRAMINGS.items():
        score = 0.0
        if concealment_key in cam.get("optimal_for", []):
            score += 1.0
        if pose_key in cam.get("optimal_for", []):
            score += 0.5
        # Bias dutch angle toward high theatrical energy
        if key == "dutch_angle_uncanny":
            score += coords.get("theatrical_energy", 0.5) * 0.8
        # Bias tight junction toward high illusion fidelity
        if key == "tight_junction":
            score += coords.get("illusion_fidelity", 0.5) * 0.6
        if score > best_score:
            best_score = score
            best_key = key
    return best_key


def _select_period(coords: Dict[str, float]) -> str:
    def score(entry, c):
        total = 0.0
        entry_coords = entry.get("coordinates", {})
        for axis, val in entry_coords.items():
            total += 1.0 - abs(val - c.get(axis, 0.5))
        return total / max(len(entry_coords), 1)
    return _select_taxonomy_element(PERIOD_AESTHETICS, coords, score)


def _build_composition(coords: Dict[str, float]) -> Dict[str, Any]:
    """Map 5D coordinates to full compositional specification."""
    concealment_key = _select_concealment(coords)
    head_key = _select_head_placement(coords)
    pose_key = _select_body_pose(coords)
    camera_key = _select_camera(coords, concealment_key, pose_key)
    period_key = _select_period(coords)

    concealment = CONCEALMENT_ARCHITECTURES[concealment_key]
    head = HEAD_PLACEMENTS[head_key]
    pose = BODY_POSES[pose_key]
    camera = CAMERA_FRAMINGS[camera_key]
    period = PERIOD_AESTHETICS[period_key]

    return {
        "coordinates": coords,
        "nearest_visual_type": _nearest_visual_type(coords),
        "concealment": {
            "key": concealment_key,
            "name": concealment["name"],
            "geometric_spec": concealment["geometric_spec"]
        },
        "head_placement": {
            "key": head_key,
            "name": head["name"],
            "geometric_spec": head["geometric_spec"]
        },
        "body_pose": {
            "key": pose_key,
            "name": pose["name"],
            "geometric_spec": pose["geometric_spec"]
        },
        "camera_framing": {
            "key": camera_key,
            "name": camera["name"],
            "geometric_spec": camera["geometric_spec"],
            "focal_length": camera["focal_length_equiv"]
        },
        "period_aesthetic": {
            "key": period_key,
            "name": period["name"],
            "visual_treatment": period["visual_treatment"],
            "texture_spec": period["texture_spec"]
        }
    }


def _build_prompt(composition: Dict[str, Any]) -> str:
    """Generate image-generation-ready prompt from composition parameters.

    Uses explicit geometric specifications per user preferences — angles,
    distances, spatial relationships rather than suggestive descriptions.
    """
    coords = composition["coordinates"]
    concealment = composition["concealment"]
    head = composition["head_placement"]
    pose = composition["body_pose"]
    camera = composition["camera_framing"]
    period = composition["period_aesthetic"]

    # Build the prompt with explicit geometric specs
    sections = []

    # Scene setup
    sections.append(f"Horsemaning photograph. {period['visual_treatment']}.")

    # Body specification
    sections.append(
        f"Headless body in {pose['name'].lower()} pose: {pose['geometric_spec']}. "
        f"Neck terminus cleanly hidden by {concealment['name'].lower()} — {concealment['geometric_spec']}."
    )

    # Head specification
    sections.append(
        f"Detached head in {head['name'].lower()} position: {head['geometric_spec']}. "
        f"Head expression "
        + ("serene and composed" if coords.get("tonal_register", 0.5) < 0.4
           else "theatrically dramatic, eyes wide" if coords.get("tonal_register", 0.5) > 0.7
           else "neutral with subtle amusement")
        + "."
    )

    # Camera specification
    sections.append(
        f"Camera: {camera['geometric_spec']}. "
        f"Focal length equivalent {camera['focal_length']}."
    )

    # Illusion fidelity note
    fidelity = coords.get("illusion_fidelity", 0.5)
    if fidelity > 0.7:
        sections.append(
            "Two participants' bodies aligned to read as single continuous figure. "
            "Clothing, skin tone, and posture matched for seamless illusion. "
            "Concealment boundary invisible to viewer."
        )
    elif fidelity > 0.4:
        sections.append(
            "Illusion convincing at first glance but seams visible on inspection. "
            "Slight mismatch in clothing or posture adds charming imperfection."
        )
    else:
        sections.append(
            "Deliberately imperfect illusion — the trick is part of the fun. "
            "Visible staging, participants may be smiling or laughing."
        )

    # Texture and processing
    sections.append(f"Texture treatment: {period['texture_spec']}.")

    return " ".join(sections)


# ═══════════════════════════════════════════════════════════════════
# MCP TOOLS — Layer 3: External Interface
# ═══════════════════════════════════════════════════════════════════

@mcp.tool(
    name="get_horsemaning_visual_types",
    annotations={
        "title": "List Horsemaning Visual Types",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def get_horsemaning_visual_types() -> str:
    """List all canonical horsemaning visual types with their 5D coordinates and keywords.

    Returns a catalog of pre-composed aesthetic presets spanning the horsemaning
    tradition from authentic 1920s parlor pranks to surrealist fine art interpretations.

    Returns:
        str: JSON array of visual types with name, description, coordinates, and keywords.
    """
    result = []
    for key, vt in VISUAL_TYPES.items():
        result.append({
            "key": key,
            "name": vt["name"],
            "description": vt["description"],
            "coordinates": vt["coordinates"],
            "keywords": vt["keywords"]
        })
    return json.dumps(result, indent=2)


@mcp.tool(
    name="get_horsemaning_coordinates",
    annotations={
        "title": "Get Horsemaning Coordinates",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def get_horsemaning_coordinates(
    visual_type: str = Field(
        description="Key of the visual type to retrieve coordinates for (e.g., 'parlor_prank', 'gothic_tableau')"
    )
) -> str:
    """Extract normalized 5D parameter coordinates for a canonical horsemaning state.

    Axes: illusion_fidelity (0=obvious trick → 1=seamless), tonal_register (0=playful → 1=macabre),
    period_authenticity (0=contemporary → 1=1920s accurate), theatrical_energy (0=static → 1=dynamic),
    spatial_complexity (0=simple divider → 1=multi-plane architecture).

    Args:
        visual_type: Key identifying the canonical visual type.

    Returns:
        str: JSON object with coordinates, defaults, and description.
    """
    if visual_type not in VISUAL_TYPES:
        available = list(VISUAL_TYPES.keys())
        return json.dumps({
            "error": f"Unknown visual type '{visual_type}'",
            "available_types": available
        }, indent=2)

    vt = VISUAL_TYPES[visual_type]
    return json.dumps({
        "key": visual_type,
        "name": vt["name"],
        "description": vt["description"],
        "coordinates": vt["coordinates"],
        "defaults": {
            "concealment": vt["default_concealment"],
            "head_placement": vt["default_head_placement"],
            "body_pose": vt["default_body_pose"],
            "camera_framing": vt["default_camera"],
            "period_aesthetic": vt["default_period"]
        },
        "keywords": vt["keywords"],
        "axes_reference": {
            "illusion_fidelity": "0=obvious trick → 1=seamless decapitation illusion",
            "tonal_register": "0=playful comedic → 1=gothic macabre",
            "period_authenticity": "0=contemporary → 1=deeply 1920s accurate",
            "theatrical_energy": "0=static posed → 1=dynamic dramatic gesture",
            "spatial_complexity": "0=simple single divider → 1=multi-plane architectural staging"
        }
    }, indent=2)


class CompositionInput(BaseModel):
    """Input for generating horsemaning composition from 5D coordinates."""
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    illusion_fidelity: float = Field(
        default=0.5,
        description="How convincing the decapitation illusion is (0=obvious trick, 1=seamless)",
        ge=0.0, le=1.0
    )
    tonal_register: float = Field(
        default=0.5,
        description="Mood spectrum (0=playful/comedic, 1=gothic/macabre)",
        ge=0.0, le=1.0
    )
    period_authenticity: float = Field(
        default=0.5,
        description="Era accuracy (0=contemporary, 1=deeply 1920s period-accurate)",
        ge=0.0, le=1.0
    )
    theatrical_energy: float = Field(
        default=0.5,
        description="Dynamic range of body pose (0=static/posed, 1=dramatic gesture/motion)",
        ge=0.0, le=1.0
    )
    spatial_complexity: float = Field(
        default=0.5,
        description="Staging complexity (0=simple single divider, 1=multi-plane architectural setup)",
        ge=0.0, le=1.0
    )


@mcp.tool(
    name="generate_horsemaning_composition",
    annotations={
        "title": "Generate Horsemaning Composition",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def generate_horsemaning_composition(params: CompositionInput) -> str:
    """Generate detailed composition parameters mapped from 5D horsemaning coordinates.

    Deterministically selects concealment architecture, head placement, body pose,
    camera framing, and period aesthetic based on coordinate proximity scoring.
    Returns explicit geometric specifications for each compositional element.

    Args:
        params: 5D coordinate values (all 0.0-1.0).

    Returns:
        str: JSON object with full compositional specification including geometric specs.
    """
    coords = {
        "illusion_fidelity": params.illusion_fidelity,
        "tonal_register": params.tonal_register,
        "period_authenticity": params.period_authenticity,
        "theatrical_energy": params.theatrical_energy,
        "spatial_complexity": params.spatial_complexity
    }
    composition = _build_composition(coords)
    return json.dumps(composition, indent=2)


@mcp.tool(
    name="generate_horsemaning_prompt",
    annotations={
        "title": "Generate Horsemaning Image Prompt",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def generate_horsemaning_prompt(params: CompositionInput) -> str:
    """Generate an image-generation-ready prompt from 5D horsemaning coordinates.

    Produces explicit geometric specifications (angles, distances, spatial relationships)
    rather than suggestive descriptions. Suitable for text-to-image systems.

    Args:
        params: 5D coordinate values (all 0.0-1.0).

    Returns:
        str: JSON object containing the generated prompt and composition breakdown.
    """
    coords = {
        "illusion_fidelity": params.illusion_fidelity,
        "tonal_register": params.tonal_register,
        "period_authenticity": params.period_authenticity,
        "theatrical_energy": params.theatrical_energy,
        "spatial_complexity": params.spatial_complexity
    }
    composition = _build_composition(coords)
    prompt = _build_prompt(composition)
    return json.dumps({
        "prompt": prompt,
        "composition": composition,
        "coordinate_input": coords
    }, indent=2)


class TrajectoryInput(BaseModel):
    """Input for computing trajectory between two horsemaning states."""
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    start_type: Optional[str] = Field(
        default=None,
        description="Starting visual type key (e.g., 'parlor_prank'). Mutually exclusive with start_coordinates."
    )
    start_coordinates: Optional[Dict[str, float]] = Field(
        default=None,
        description="Starting 5D coordinates. Mutually exclusive with start_type."
    )
    end_type: Optional[str] = Field(
        default=None,
        description="Ending visual type key. Mutually exclusive with end_coordinates."
    )
    end_coordinates: Optional[Dict[str, float]] = Field(
        default=None,
        description="Ending 5D coordinates. Mutually exclusive with end_type."
    )
    steps: int = Field(
        default=5,
        description="Number of interpolation steps including start and end (2-20)",
        ge=2, le=20
    )


@mcp.tool(
    name="compute_horsemaning_trajectory",
    annotations={
        "title": "Compute Horsemaning Trajectory",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def compute_horsemaning_trajectory(params: TrajectoryInput) -> str:
    """Compute smooth interpolation trajectory between two horsemaning aesthetic states.

    Uses smoothstep interpolation for organic transitions. Each waypoint includes
    full 5D coordinates, nearest visual type, and generated prompt.

    Args:
        params: Start/end states (by type key or raw coordinates) and step count.

    Returns:
        str: JSON object with trajectory waypoints, each containing coordinates and prompt.
    """
    # Resolve start coordinates
    if params.start_type:
        if params.start_type not in VISUAL_TYPES:
            return json.dumps({"error": f"Unknown start type '{params.start_type}'"})
        start = VISUAL_TYPES[params.start_type]["coordinates"]
    elif params.start_coordinates:
        start = {ax: _clamp(params.start_coordinates.get(ax, 0.5)) for ax in COORDINATE_AXES}
    else:
        return json.dumps({"error": "Provide either start_type or start_coordinates"})

    # Resolve end coordinates
    if params.end_type:
        if params.end_type not in VISUAL_TYPES:
            return json.dumps({"error": f"Unknown end type '{params.end_type}'"})
        end = VISUAL_TYPES[params.end_type]["coordinates"]
    elif params.end_coordinates:
        end = {ax: _clamp(params.end_coordinates.get(ax, 0.5)) for ax in COORDINATE_AXES}
    else:
        return json.dumps({"error": "Provide either end_type or end_coordinates"})

    # Generate trajectory
    waypoints = []
    for i in range(params.steps):
        t = i / max(params.steps - 1, 1)
        coords = _interpolate_coords(start, end, t)
        composition = _build_composition(coords)
        prompt = _build_prompt(composition)
        waypoints.append({
            "step": i,
            "t": round(t, 4),
            "coordinates": coords,
            "nearest_visual_type": composition["nearest_visual_type"],
            "prompt": prompt
        })

    return json.dumps({
        "start": start,
        "end": end,
        "total_distance": round(_euclidean_distance(start, end), 4),
        "steps": params.steps,
        "waypoints": waypoints
    }, indent=2)


@mcp.tool(
    name="list_concealment_architectures",
    annotations={
        "title": "List Concealment Architectures",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def list_concealment_architectures() -> str:
    """List all horsemaning concealment architecture types with geometric specifications.

    Concealment architecture defines how the body's neck/head junction is hidden
    to create the decapitation illusion — the core structural element of horsemaning.

    Returns:
        str: JSON array of concealment types with specs, keywords, and examples.
    """
    result = []
    for key, entry in CONCEALMENT_ARCHITECTURES.items():
        result.append({
            "key": key,
            "name": entry["name"],
            "description": entry["description"],
            "geometric_spec": entry["geometric_spec"],
            "keywords": entry["keywords"],
            "illusion_strength": entry["illusion_strength"],
            "spatial_complexity": entry["spatial_complexity"],
            "examples": entry["examples"]
        })
    return json.dumps(result, indent=2)


@mcp.tool(
    name="list_head_placements",
    annotations={
        "title": "List Head Placements",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def list_head_placements() -> str:
    """List all horsemaning head placement options with geometric specifications.

    Head placement defines where and how the 'severed' head is positioned
    relative to the concealed body — key to both illusion quality and tonal mood.

    Returns:
        str: JSON array of head placement types with specs and tonal ranges.
    """
    result = []
    for key, entry in HEAD_PLACEMENTS.items():
        result.append({
            "key": key,
            "name": entry["name"],
            "description": entry["description"],
            "geometric_spec": entry["geometric_spec"],
            "tonal_range": entry["tonal_range"],
            "classic_factor": entry["classic_factor"]
        })
    return json.dumps(result, indent=2)


@mcp.tool(
    name="list_body_poses",
    annotations={
        "title": "List Body Poses",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def list_body_poses() -> str:
    """List all horsemaning body pose options with geometric specifications.

    Body pose defines the posture and gesture of the 'headless' figure —
    the primary vehicle for theatrical energy and period authenticity.

    Returns:
        str: JSON array of body poses with geometric specs and energy levels.
    """
    result = []
    for key, entry in BODY_POSES.items():
        result.append({
            "key": key,
            "name": entry["name"],
            "description": entry["description"],
            "geometric_spec": entry["geometric_spec"],
            "theatrical_energy": entry["theatrical_energy"],
            "period_associations": entry["period_associations"]
        })
    return json.dumps(result, indent=2)


@mcp.tool(
    name="list_camera_framings",
    annotations={
        "title": "List Camera Framings",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def list_camera_framings() -> str:
    """List all horsemaning camera framing options with geometric specifications.

    Camera framing defines the virtual camera position, angle, and lens
    characteristics that best sell the decapitation illusion for each staging type.

    Returns:
        str: JSON array of camera framings with geometric specs and optimal pairings.
    """
    result = []
    for key, entry in CAMERA_FRAMINGS.items():
        result.append({
            "key": key,
            "name": entry["name"],
            "description": entry["description"],
            "geometric_spec": entry["geometric_spec"],
            "focal_length_equiv": entry["focal_length_equiv"],
            "optimal_for": entry["optimal_for"]
        })
    return json.dumps(result, indent=2)


@mcp.tool(
    name="list_period_aesthetics",
    annotations={
        "title": "List Period Aesthetics",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def list_period_aesthetics() -> str:
    """List all horsemaning period aesthetic options with visual treatment specs.

    Period aesthetic defines the photographic era, color science, texture treatment,
    and environmental styling that contextualizes the horsemaning image.

    Returns:
        str: JSON array of period aesthetics with visual treatments and texture specs.
    """
    result = []
    for key, entry in PERIOD_AESTHETICS.items():
        result.append({
            "key": key,
            "name": entry["name"],
            "description": entry["description"],
            "keywords": entry["keywords"],
            "visual_treatment": entry["visual_treatment"],
            "texture_spec": entry["texture_spec"],
            "coordinates": entry.get("coordinates", {})
        })
    return json.dumps(result, indent=2)


class SearchInput(BaseModel):
    """Input for keyword search across horsemaning aesthetic domains."""
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    keyword: str = Field(
        description="Search keyword to match against names, descriptions, and keyword lists",
        min_length=1, max_length=100
    )


@mcp.tool(
    name="search_horsemaning_aesthetics",
    annotations={
        "title": "Search Horsemaning Aesthetics",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def search_horsemaning_aesthetics(params: SearchInput) -> str:
    """Search all horsemaning aesthetic domains by keyword relevance.

    Searches across visual types, concealment architectures, head placements,
    body poses, camera framings, and period aesthetics for matching terms.

    Args:
        params: Search keyword.

    Returns:
        str: JSON object with categorized search results.
    """
    keyword = params.keyword.lower()
    results = {"visual_types": [], "concealments": [], "head_placements": [],
               "body_poses": [], "camera_framings": [], "period_aesthetics": []}

    def _matches(entry: Dict, fields: List[str]) -> bool:
        for f in fields:
            val = entry.get(f, "")
            if isinstance(val, str) and keyword in val.lower():
                return True
            if isinstance(val, list) and any(keyword in str(v).lower() for v in val):
                return True
        return False

    for key, vt in VISUAL_TYPES.items():
        if _matches(vt, ["name", "description", "keywords"]):
            results["visual_types"].append({"key": key, "name": vt["name"], "description": vt["description"]})

    for key, entry in CONCEALMENT_ARCHITECTURES.items():
        if _matches(entry, ["name", "description", "keywords"]):
            results["concealments"].append({"key": key, "name": entry["name"]})

    for key, entry in HEAD_PLACEMENTS.items():
        if _matches(entry, ["name", "description", "keywords"]):
            results["head_placements"].append({"key": key, "name": entry["name"]})

    for key, entry in BODY_POSES.items():
        if _matches(entry, ["name", "description", "keywords"]):
            results["body_poses"].append({"key": key, "name": entry["name"]})

    for key, entry in CAMERA_FRAMINGS.items():
        if _matches(entry, ["name", "description"]):
            results["camera_framings"].append({"key": key, "name": entry["name"]})

    for key, entry in PERIOD_AESTHETICS.items():
        if _matches(entry, ["name", "description", "keywords"]):
            results["period_aesthetics"].append({"key": key, "name": entry["name"]})

    total = sum(len(v) for v in results.values())
    return json.dumps({"keyword": params.keyword, "total_matches": total, "results": results}, indent=2)


# ═══════════════════════════════════════════════════════════════════
# PHASE 2.6 — Rhythmic Presets: Forced-Orbit Oscillations
# ═══════════════════════════════════════════════════════════════════
#
# Forced-orbit integration between canonical horsemaning states.
# Each preset defines a periodic trajectory oscillating between two
# visual type endpoints. Guaranteed periodic closure with zero drift
# via np.linspace phase arithmetic.
#
# Period selection rationale:
#   - Period 20: overlap with microscopy illumination_cycle
#   - Period 24: overlap with microscopy focus_sweep
#   - Period 16: overlap with catastrophe complexity_cascade
#   - Period 18: overlap with nuclear shockwave_rhythm
#   - Period 12: gap-filler, overlap with diatom/heraldic
# ═══════════════════════════════════════════════════════════════════

CANONICAL_STATES = {
    "parlor_prank": {
        "illusion_fidelity": 0.8,
        "tonal_register": 0.2,
        "period_authenticity": 0.9,
        "theatrical_energy": 0.2,
        "spatial_complexity": 0.4
    },
    "gothic_tableau": {
        "illusion_fidelity": 0.7,
        "tonal_register": 0.9,
        "period_authenticity": 0.5,
        "theatrical_energy": 0.8,
        "spatial_complexity": 0.7
    },
    "garden_party_gag": {
        "illusion_fidelity": 0.6,
        "tonal_register": 0.1,
        "period_authenticity": 0.7,
        "theatrical_energy": 0.3,
        "spatial_complexity": 0.3
    },
    "headless_horseman": {
        "illusion_fidelity": 0.9,
        "tonal_register": 0.8,
        "period_authenticity": 0.4,
        "theatrical_energy": 0.9,
        "spatial_complexity": 0.5
    },
    "surreal_dislocation": {
        "illusion_fidelity": 0.5,
        "tonal_register": 0.6,
        "period_authenticity": 0.2,
        "theatrical_energy": 0.3,
        "spatial_complexity": 0.9
    },
    "snapshot_hijinks": {
        "illusion_fidelity": 0.4,
        "tonal_register": 0.05,
        "period_authenticity": 0.6,
        "theatrical_energy": 0.5,
        "spatial_complexity": 0.2
    },
    "spirit_photograph": {
        "illusion_fidelity": 0.6,
        "tonal_register": 0.7,
        "period_authenticity": 0.85,
        "theatrical_energy": 0.4,
        "spatial_complexity": 0.6
    },
    "architectural_impossibility": {
        "illusion_fidelity": 0.85,
        "tonal_register": 0.4,
        "period_authenticity": 0.3,
        "theatrical_energy": 0.2,
        "spatial_complexity": 1.0
    }
}

HORSEMANING_RHYTHMIC_PRESETS = {
    "tone_shift": {
        "description": "Playful parlor prank drifts into gothic macabre and back — mood oscillation across the tonal register axis",
        "state_a": "parlor_prank",
        "state_b": "gothic_tableau",
        "pattern": "sinusoidal",
        "num_cycles": 3,
        "steps_per_cycle": 20
    },
    "staging_evolution": {
        "description": "Simple garden staging evolves toward complex architectural concealment — spatial complexity ramp",
        "state_a": "garden_party_gag",
        "state_b": "architectural_impossibility",
        "pattern": "triangular",
        "num_cycles": 2,
        "steps_per_cycle": 24
    },
    "energy_pulse": {
        "description": "Ghostly Victorian calm erupts into headless horseman theatrics — theatrical energy spikes",
        "state_a": "spirit_photograph",
        "state_b": "headless_horseman",
        "pattern": "sinusoidal",
        "num_cycles": 4,
        "steps_per_cycle": 16
    },
    "era_drift": {
        "description": "Mid-century snapshot looseness crystallizes into formal 1920s parlor staging — period authenticity shift",
        "state_a": "snapshot_hijinks",
        "state_b": "parlor_prank",
        "pattern": "sinusoidal",
        "num_cycles": 3,
        "steps_per_cycle": 18
    },
    "illusion_toggle": {
        "description": "Sharp toggle between surreal art dislocation and high-fidelity horseman spectacle — binary illusion/energy switch",
        "state_a": "surreal_dislocation",
        "state_b": "headless_horseman",
        "pattern": "square",
        "num_cycles": 4,
        "steps_per_cycle": 12
    }
}


def _phase26_generate_oscillation(
    num_steps: int,
    num_cycles: float,
    pattern: str
) -> np.ndarray:
    """Generate oscillation alpha values in [0, 1] for forced-orbit integration.

    Uses rational phase arithmetic for square/triangular waves to avoid
    floating-point boundary errors at cycle transitions.

    Args:
        num_steps: Total number of trajectory steps.
        num_cycles: Number of complete oscillation cycles.
        pattern: One of 'sinusoidal', 'triangular', 'square'.

    Returns:
        1D numpy array of alpha values, shape (num_steps,).
    """
    if pattern == "sinusoidal":
        t = np.linspace(0.0, 2.0 * np.pi * num_cycles, num_steps, endpoint=False)
        return 0.5 * (1.0 + np.sin(t))

    elif pattern == "triangular":
        alpha = np.empty(num_steps)
        for i in range(num_steps):
            phase = (num_cycles * i / num_steps) % 1.0
            alpha[i] = 2.0 * phase if phase < 0.5 else 2.0 * (1.0 - phase)
        return alpha

    elif pattern == "square":
        alpha = np.empty(num_steps)
        for i in range(num_steps):
            phase = (num_cycles * i / num_steps) % 1.0
            alpha[i] = 0.0 if phase < 0.5 else 1.0
        return alpha

    else:
        raise ValueError(f"Unknown oscillation pattern: {pattern}")


def _phase26_apply_preset(preset_name: str) -> dict:
    """Apply a Phase 2.6 rhythmic preset, generating a complete oscillation trajectory.

    Forced-orbit method: each step samples the interpolation between state_a and
    state_b at the oscillation-determined alpha. Guaranteed periodic closure with
    zero drift because alpha is computed from rational phase arithmetic.

    Args:
        preset_name: Key into HORSEMANING_RHYTHMIC_PRESETS.

    Returns:
        Dict with preset metadata, trajectory waypoints (each with coordinates,
        nearest visual type, and generated prompt), and closure validation.
    """
    if preset_name not in HORSEMANING_RHYTHMIC_PRESETS:
        return {
            "error": f"Unknown preset '{preset_name}'",
            "available_presets": list(HORSEMANING_RHYTHMIC_PRESETS.keys())
        }

    preset = HORSEMANING_RHYTHMIC_PRESETS[preset_name]
    state_a_id = preset["state_a"]
    state_b_id = preset["state_b"]

    if state_a_id not in CANONICAL_STATES or state_b_id not in CANONICAL_STATES:
        return {"error": f"Canonical state not found: {state_a_id} or {state_b_id}"}

    state_a = CANONICAL_STATES[state_a_id]
    state_b = CANONICAL_STATES[state_b_id]

    num_cycles = preset["num_cycles"]
    steps_per_cycle = preset["steps_per_cycle"]
    total_steps = num_cycles * steps_per_cycle

    # Generate oscillation alpha values
    alpha = _phase26_generate_oscillation(total_steps, num_cycles, preset["pattern"])

    # Build coordinate vectors
    vec_a = np.array([state_a[ax] for ax in COORDINATE_AXES])
    vec_b = np.array([state_b[ax] for ax in COORDINATE_AXES])

    # Interpolate trajectory
    trajectory = np.outer(1.0 - alpha, vec_a) + np.outer(alpha, vec_b)

    # Clip to [0, 1] bounds
    trajectory = np.clip(trajectory, 0.0, 1.0)

    # Build waypoints with compositions and prompts
    waypoints = []
    for step_idx in range(total_steps):
        coords = {
            ax: round(float(trajectory[step_idx, j]), 4)
            for j, ax in enumerate(COORDINATE_AXES)
        }
        composition = _build_composition(coords)
        prompt = _build_prompt(composition)
        waypoints.append({
            "step": step_idx,
            "cycle": step_idx // steps_per_cycle,
            "phase_in_cycle": round((step_idx % steps_per_cycle) / steps_per_cycle, 4),
            "alpha": round(float(alpha[step_idx]), 4),
            "coordinates": coords,
            "nearest_visual_type": composition["nearest_visual_type"],
            "prompt": prompt
        })

    # Closure validation: periodic closure = distance between step 0 and step steps_per_cycle
    # For forced orbits, this should be exactly 0.0 (trajectory repeats every period)
    if total_steps > steps_per_cycle:
        closure_drift = float(np.linalg.norm(trajectory[0] - trajectory[steps_per_cycle]))
    else:
        closure_drift = float(np.linalg.norm(trajectory[0] - trajectory[-1]))
    # Also validate all coordinates remain in bounds
    bounds_min = float(trajectory.min())
    bounds_max = float(trajectory.max())

    return {
        "preset_name": preset_name,
        "description": preset["description"],
        "state_a": state_a_id,
        "state_b": state_b_id,
        "pattern": preset["pattern"],
        "num_cycles": num_cycles,
        "steps_per_cycle": steps_per_cycle,
        "total_steps": total_steps,
        "period": steps_per_cycle,
        "validation": {
            "closure_drift": round(closure_drift, 6),
            "bounds_valid": bool(bounds_min >= 0.0 and bounds_max <= 1.0),
            "bounds_range": [round(bounds_min, 4), round(bounds_max, 4)]
        },
        "waypoints": waypoints
    }


def _phase26_compute_trajectory(
    start_state: str,
    end_state: str,
    num_steps: int = 48,
    pattern: str = "sinusoidal"
) -> dict:
    """Compute smooth interpolation trajectory between two canonical states.

    Unlike apply_preset which uses predefined configurations, this allows
    ad-hoc trajectory computation between any two canonical states.

    Args:
        start_state: Canonical state key for trajectory origin.
        end_state: Canonical state key for trajectory destination.
        num_steps: Number of trajectory steps (default 48).
        pattern: Oscillation pattern for the trajectory.

    Returns:
        Dict with trajectory waypoints and metadata.
    """
    if start_state not in CANONICAL_STATES:
        return {"error": f"Unknown start state '{start_state}'",
                "available_states": list(CANONICAL_STATES.keys())}
    if end_state not in CANONICAL_STATES:
        return {"error": f"Unknown end state '{end_state}'",
                "available_states": list(CANONICAL_STATES.keys())}

    state_a = CANONICAL_STATES[start_state]
    state_b = CANONICAL_STATES[end_state]
    vec_a = np.array([state_a[ax] for ax in COORDINATE_AXES])
    vec_b = np.array([state_b[ax] for ax in COORDINATE_AXES])

    # Single-cycle interpolation (linear sweep, not oscillation)
    t_values = np.linspace(0.0, 1.0, num_steps)
    trajectory = np.outer(1.0 - t_values, vec_a) + np.outer(t_values, vec_b)
    trajectory = np.clip(trajectory, 0.0, 1.0)

    waypoints = []
    for i in range(num_steps):
        coords = {
            ax: round(float(trajectory[i, j]), 4)
            for j, ax in enumerate(COORDINATE_AXES)
        }
        composition = _build_composition(coords)
        waypoints.append({
            "step": i,
            "t": round(float(t_values[i]), 4),
            "coordinates": coords,
            "nearest_visual_type": composition["nearest_visual_type"],
            "prompt": _build_prompt(composition)
        })

    distance = float(np.linalg.norm(vec_b - vec_a))
    return {
        "start_state": start_state,
        "end_state": end_state,
        "num_steps": num_steps,
        "morphospace_distance": round(distance, 4),
        "waypoints": waypoints
    }


def _phase26_generate_sequence(
    preset_name: str,
    num_cycles: int = 2,
    mode: str = "oscillation"
) -> dict:
    """Generate rhythmic oscillation between two horsemaning configurations.

    Supports full oscillation (A→B→A repeated) or single sweep (A→B).

    Args:
        preset_name: Key into HORSEMANING_RHYTHMIC_PRESETS.
        num_cycles: Override number of cycles (default 2).
        mode: 'oscillation' for A↔B cycling, 'sweep' for single A→B.

    Returns:
        Dict with sequence metadata and keyframes.
    """
    if preset_name not in HORSEMANING_RHYTHMIC_PRESETS:
        return {
            "error": f"Unknown preset '{preset_name}'",
            "available_presets": list(HORSEMANING_RHYTHMIC_PRESETS.keys())
        }

    preset = HORSEMANING_RHYTHMIC_PRESETS[preset_name]
    state_a_id = preset["state_a"]
    state_b_id = preset["state_b"]
    state_a = CANONICAL_STATES[state_a_id]
    state_b = CANONICAL_STATES[state_b_id]
    steps_per_cycle = preset["steps_per_cycle"]
    pattern = preset["pattern"]

    if mode == "sweep":
        total_steps = steps_per_cycle
        alpha = np.linspace(0.0, 1.0, total_steps)
    else:
        total_steps = num_cycles * steps_per_cycle
        alpha = _phase26_generate_oscillation(total_steps, num_cycles, pattern)

    vec_a = np.array([state_a[ax] for ax in COORDINATE_AXES])
    vec_b = np.array([state_b[ax] for ax in COORDINATE_AXES])
    trajectory = np.outer(1.0 - alpha, vec_a) + np.outer(alpha, vec_b)
    trajectory = np.clip(trajectory, 0.0, 1.0)

    # Sample keyframes at regular intervals (every quarter-cycle)
    keyframe_interval = max(1, steps_per_cycle // 4)
    keyframes = []
    for i in range(0, total_steps, keyframe_interval):
        coords = {
            ax: round(float(trajectory[i, j]), 4)
            for j, ax in enumerate(COORDINATE_AXES)
        }
        composition = _build_composition(coords)
        keyframes.append({
            "step": i,
            "alpha": round(float(alpha[i]), 4),
            "coordinates": coords,
            "nearest_visual_type": composition["nearest_visual_type"],
            "prompt": _build_prompt(composition)
        })

    return {
        "preset_name": preset_name,
        "description": preset["description"],
        "mode": mode,
        "state_a": state_a_id,
        "state_b": state_b_id,
        "pattern": pattern,
        "steps_per_cycle": steps_per_cycle,
        "num_cycles": num_cycles if mode == "oscillation" else 1,
        "total_steps": total_steps,
        "total_keyframes": len(keyframes),
        "keyframes": keyframes
    }


# ── Phase 2.6 MCP Tool Wrappers ──────────────────────────────────


class PresetInput(BaseModel):
    """Input for applying a Phase 2.6 rhythmic preset."""
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    preset_name: str = Field(
        description="Key of the rhythmic preset to apply (e.g., 'tone_shift', 'energy_pulse')"
    )


@mcp.tool(
    name="apply_horsemaning_preset",
    annotations={
        "title": "Apply Horsemaning Rhythmic Preset",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def apply_horsemaning_preset(params: PresetInput) -> str:
    """Apply a Phase 2.6 rhythmic preset, generating a complete oscillation
    trajectory between two canonical horsemaning states.

    Forced-orbit method guarantees periodic closure with zero drift.
    Each waypoint includes 5D coordinates, nearest visual type, and
    image-generation-ready prompt with explicit geometric specifications.

    Available presets:
      - tone_shift (period 20): parlor_prank ↔ gothic_tableau
      - staging_evolution (period 24): garden_party_gag ↔ architectural_impossibility
      - energy_pulse (period 16): spirit_photograph ↔ headless_horseman
      - era_drift (period 18): snapshot_hijinks ↔ parlor_prank
      - illusion_toggle (period 12): surreal_dislocation ↔ headless_horseman

    Args:
        params: Preset name to apply.

    Returns:
        str: JSON with trajectory waypoints, closure validation, and prompts.
    """
    result = _phase26_apply_preset(params.preset_name)
    return json.dumps(result, indent=2)


@mcp.tool(
    name="list_horsemaning_presets",
    annotations={
        "title": "List Horsemaning Rhythmic Presets",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def list_horsemaning_presets() -> str:
    """List all available Phase 2.6 rhythmic presets with their parameters.

    Each preset defines a forced-orbit oscillation between two canonical
    horsemaning states at a specific period and waveform pattern.

    Returns:
        str: JSON array of preset configurations with metadata.
    """
    result = []
    for key, preset in HORSEMANING_RHYTHMIC_PRESETS.items():
        state_a = CANONICAL_STATES.get(preset["state_a"], {})
        state_b = CANONICAL_STATES.get(preset["state_b"], {})
        result.append({
            "key": key,
            "description": preset["description"],
            "state_a": preset["state_a"],
            "state_b": preset["state_b"],
            "pattern": preset["pattern"],
            "num_cycles": preset["num_cycles"],
            "steps_per_cycle": preset["steps_per_cycle"],
            "period": preset["steps_per_cycle"],
            "total_steps": preset["num_cycles"] * preset["steps_per_cycle"],
            "state_a_coordinates": state_a,
            "state_b_coordinates": state_b
        })
    return json.dumps(result, indent=2)


class TrajectoryBetweenStatesInput(BaseModel):
    """Input for computing trajectory between two canonical states."""
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    start_state: str = Field(
        description="Starting canonical state key (e.g., 'parlor_prank')"
    )
    end_state: str = Field(
        description="Ending canonical state key (e.g., 'gothic_tableau')"
    )
    num_steps: int = Field(
        default=48,
        description="Number of trajectory steps (4-200)",
        ge=4, le=200
    )


@mcp.tool(
    name="compute_horsemaning_state_trajectory",
    annotations={
        "title": "Compute Trajectory Between Canonical States",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def compute_horsemaning_state_trajectory(params: TrajectoryBetweenStatesInput) -> str:
    """Compute smooth interpolation trajectory between two canonical horsemaning states.

    Linear sweep from start to end state through 5D parameter space.
    Each waypoint includes coordinates, nearest visual type, and prompt.

    Available states: parlor_prank, gothic_tableau, garden_party_gag,
    headless_horseman, surreal_dislocation, snapshot_hijinks,
    spirit_photograph, architectural_impossibility.

    Args:
        params: Start state, end state, and step count.

    Returns:
        str: JSON with trajectory waypoints and morphospace distance.
    """
    result = _phase26_compute_trajectory(
        params.start_state, params.end_state, params.num_steps
    )
    return json.dumps(result, indent=2)


class SequenceInput(BaseModel):
    """Input for generating a rhythmic horsemaning sequence."""
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    preset_name: str = Field(
        description="Key of the rhythmic preset"
    )
    num_cycles: int = Field(
        default=2,
        description="Number of oscillation cycles (1-10)",
        ge=1, le=10
    )
    mode: str = Field(
        default="oscillation",
        description="'oscillation' for A↔B cycling, 'sweep' for single A→B"
    )

    @field_validator("mode")
    @classmethod
    def validate_mode(cls, v: str) -> str:
        if v not in ("oscillation", "sweep"):
            raise ValueError("mode must be 'oscillation' or 'sweep'")
        return v


@mcp.tool(
    name="generate_rhythmic_horsemaning_sequence",
    annotations={
        "title": "Generate Rhythmic Horsemaning Sequence",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def generate_rhythmic_horsemaning_sequence(params: SequenceInput) -> str:
    """Generate rhythmic oscillation between two horsemaning configurations.

    Samples keyframes at quarter-cycle intervals for practical use in
    image generation sequences. Each keyframe includes full composition
    parameters and an image-generation-ready prompt.

    Args:
        params: Preset name, cycle count, and mode (oscillation vs sweep).

    Returns:
        str: JSON with keyframes, each containing coordinates and prompt.
    """
    result = _phase26_generate_sequence(
        params.preset_name, params.num_cycles, params.mode
    )
    return json.dumps(result, indent=2)


# ═══════════════════════════════════════════════════════════════════
# PHASE 2.7 — Attractor Visualization Prompt Generation
# ═══════════════════════════════════════════════════════════════════
#
# Translates arbitrary 5D morphospace coordinates into image-generation-
# ready prompts via nearest-neighbor visual vocabulary matching.
#
# Visual vocabulary maps each canonical state to a set of concrete
# visual keywords (materials, structures, moods, lighting) suitable for
# text-to-image systems. Intermediate coordinates blend vocabularies
# from the nearest canonical states weighted by inverse distance.
# ═══════════════════════════════════════════════════════════════════

HORSEMANING_VISUAL_VOCABULARY = {
    "parlor_prank": {
        "keywords": [
            "1920s drawing room interior",
            "wingback chair with antimacassar",
            "sepia silver gelatin photograph",
            "head resting on polished side table",
            "formal period clothing with bow tie",
            "soft directional window light",
            "controlled comedic staging",
            "fine grain emulsion texture"
        ]
    },
    "gothic_tableau": {
        "keywords": [
            "candlelit stone hall with vaulted ceiling",
            "head presented on ornate silver platter",
            "dramatic chiaroscuro lighting with deep shadow pools",
            "theatrical swooning gesture at 30° torso lean",
            "dark romantic textiles and heavy draping",
            "crushed blacks with warm highlight bias",
            "macabre ceremonial atmosphere",
            "heavy grain painterly texture"
        ]
    },
    "garden_party_gag": {
        "keywords": [
            "sunlit garden with manicured hedge",
            "head resting on low garden wall",
            "bright even outdoor illumination",
            "lighthearted playful mood",
            "period garden party attire with straw hat",
            "wide establishing framing at 28mm equivalent",
            "simple horizontal divider concealment",
            "soft warm color palette"
        ]
    },
    "headless_horseman": {
        "keywords": [
            "head tucked under arm at hip height",
            "dramatic stance with dynamic weight shift",
            "nocturnal blue-black atmosphere",
            "low angle heroic camera at 20° upward tilt",
            "high-fidelity seamless decapitation illusion",
            "theatrical energy with implied momentum",
            "Washington Irving gothic Americana",
            "strong directional moonlight"
        ]
    },
    "surreal_dislocation": {
        "keywords": [
            "impossible spatial relationship between head and body",
            "multiple layered depth planes with parallax",
            "hyperreal rendering of impossible scene",
            "neutral cool palette with even illumination",
            "contemplative seated figure with absent gaze",
            "dutch angle at 20° frame rotation",
            "smooth matte finish with minimal grain",
            "uncanny calm surrealist atmosphere"
        ]
    },
    "snapshot_hijinks": {
        "keywords": [
            "Kodachrome warm saturated color",
            "casual spontaneous snapshot composition",
            "suburban domestic setting with lawn furniture",
            "head at ground level with cheek on grass",
            "active motion body with forward lean",
            "mid-century vacation family album feel",
            "slight magenta shift in highlights",
            "deliberately imperfect visible staging"
        ]
    },
    "spirit_photograph": {
        "keywords": [
            "Victorian wet plate collodion aesthetic",
            "ethereal floating head above seated body",
            "deep blacks with albumen print tonality",
            "ghostly double exposure transparency",
            "heavy draping against dark studio backdrop",
            "sharp center with rapid edge falloff",
            "plate imperfections and chemical staining",
            "séance parlor atmospheric haze"
        ]
    },
    "architectural_impossibility": {
        "keywords": [
            "head visible through window while body sits inside",
            "three or more depth planes exploiting parallax",
            "complex architectural concealment via alcove and sill",
            "clean contemporary high dynamic range rendering",
            "wide establishing shot at 28mm showing full environment",
            "seamless illusion with matched skin tone and clothing",
            "multiple spatial zones creating visual puzzle",
            "neutral color science with full tonal range"
        ]
    }
}


def _extract_visual_vocabulary(
    coords: Dict[str, float],
    strength: float = 1.0
) -> dict:
    """Extract visual vocabulary from 5D coordinates via nearest-neighbor matching.

    Finds the nearest canonical state in Euclidean distance and returns its
    visual keywords. For intermediate positions, blends keywords from the
    two nearest states weighted by inverse distance.

    Args:
        coords: Dict of 5D horsemaning coordinates.
        strength: Weighting factor [0.0-1.0] for keyword contribution in
                  multi-domain compositions.

    Returns:
        Dict with nearest_type, distance, keywords, and strength.
    """
    coord_vec = np.array([coords.get(ax, 0.5) for ax in COORDINATE_AXES])

    # Compute distances to all canonical states
    distances = {}
    for state_key, state_coords in CANONICAL_STATES.items():
        state_vec = np.array([state_coords[ax] for ax in COORDINATE_AXES])
        distances[state_key] = float(np.linalg.norm(coord_vec - state_vec))

    # Sort by distance
    sorted_states = sorted(distances.items(), key=lambda x: x[1])
    nearest_key = sorted_states[0][0]
    nearest_dist = sorted_states[0][1]

    # If very close to a canonical state, use its keywords directly
    if nearest_dist < 0.05 or len(sorted_states) < 2:
        keywords = list(HORSEMANING_VISUAL_VOCABULARY[nearest_key]["keywords"])
    else:
        # Blend keywords from two nearest states weighted by inverse distance
        second_key = sorted_states[1][0]
        second_dist = sorted_states[1][1]

        # Weight: closer state contributes more keywords
        total = nearest_dist + second_dist
        if total < 1e-10:
            w1 = 0.5
        else:
            w1 = 1.0 - (nearest_dist / total)

        primary_kw = HORSEMANING_VISUAL_VOCABULARY[nearest_key]["keywords"]
        secondary_kw = HORSEMANING_VISUAL_VOCABULARY[second_key]["keywords"]

        # Take proportional keywords from each
        n_primary = max(1, round(len(primary_kw) * w1))
        n_secondary = max(1, min(len(secondary_kw), 8 - n_primary))

        keywords = list(primary_kw[:n_primary]) + list(secondary_kw[:n_secondary])

    return {
        "nearest_type": nearest_key,
        "distance": round(nearest_dist, 4),
        "keywords": keywords,
        "strength": round(strength, 4)
    }


def _generate_attractor_prompt(
    coords: Dict[str, float],
    mode: str = "composite"
) -> dict:
    """Generate image-generation-ready prompt from attractor coordinates.

    Combines Phase 2.7 visual vocabulary extraction with the existing
    geometric composition pipeline to produce rich, specific prompts.

    Modes:
      - composite: Single blended prompt combining vocabulary + geometry
      - vocabulary_only: Just the visual keywords from nearest-neighbor matching
      - geometric_only: Just the geometric composition specs (existing pipeline)

    Args:
        coords: Dict of 5D horsemaning coordinates.
        mode: Prompt generation mode.

    Returns:
        Dict with prompt, vocabulary analysis, and composition details.
    """
    # Extract vocabulary
    vocab = _extract_visual_vocabulary(coords)

    # Build geometric composition
    composition = _build_composition(coords)
    geometric_prompt = _build_prompt(composition)

    if mode == "vocabulary_only":
        # Build prompt from vocabulary keywords alone
        prompt = "Horsemaning photograph. " + ", ".join(vocab["keywords"]) + "."
        return {
            "mode": mode,
            "prompt": prompt,
            "vocabulary": vocab,
            "coordinates": coords
        }

    elif mode == "geometric_only":
        return {
            "mode": mode,
            "prompt": geometric_prompt,
            "composition": composition,
            "coordinates": coords
        }

    else:  # composite
        # Merge vocabulary keywords with geometric prompt
        # Lead with vocabulary atmosphere, follow with geometric precision
        vocab_section = ", ".join(vocab["keywords"][:4])
        prompt = (
            f"Horsemaning photograph. {vocab_section}. "
            f"{geometric_prompt}"
        )
        return {
            "mode": "composite",
            "prompt": prompt,
            "vocabulary": vocab,
            "composition": composition,
            "coordinates": coords
        }


# ── Phase 2.7 MCP Tool Wrappers ──────────────────────────────────


class AttractorPromptInput(BaseModel):
    """Input for generating attractor visualization prompt."""
    model_config = ConfigDict(str_strip_whitespace=True, extra="forbid")

    illusion_fidelity: float = Field(
        default=0.5, ge=0.0, le=1.0,
        description="Illusion convincingness (0=obvious trick, 1=seamless)"
    )
    tonal_register: float = Field(
        default=0.5, ge=0.0, le=1.0,
        description="Mood (0=playful/comedic, 1=gothic/macabre)"
    )
    period_authenticity: float = Field(
        default=0.5, ge=0.0, le=1.0,
        description="Era accuracy (0=contemporary, 1=1920s accurate)"
    )
    theatrical_energy: float = Field(
        default=0.5, ge=0.0, le=1.0,
        description="Dynamic range (0=static, 1=dramatic gesture)"
    )
    spatial_complexity: float = Field(
        default=0.5, ge=0.0, le=1.0,
        description="Staging complexity (0=simple divider, 1=multi-plane architecture)"
    )
    mode: str = Field(
        default="composite",
        description="Prompt mode: 'composite' (vocabulary+geometry), 'vocabulary_only', or 'geometric_only'"
    )

    @field_validator("mode")
    @classmethod
    def validate_mode(cls, v: str) -> str:
        if v not in ("composite", "vocabulary_only", "geometric_only"):
            raise ValueError("mode must be 'composite', 'vocabulary_only', or 'geometric_only'")
        return v


@mcp.tool(
    name="generate_horsemaning_attractor_prompt",
    annotations={
        "title": "Generate Horsemaning Attractor Visualization Prompt",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def generate_horsemaning_attractor_prompt(params: AttractorPromptInput) -> str:
    """Generate image-generation-ready prompt from 5D attractor coordinates
    using Phase 2.7 nearest-neighbor visual vocabulary matching.

    Combines domain-specific visual keywords (materials, lighting, mood,
    staging details) with explicit geometric composition specifications
    (angles, distances, spatial relationships) for rich, actionable prompts.

    Three modes:
      - composite: Full prompt blending vocabulary atmosphere + geometric precision
      - vocabulary_only: Visual keywords from nearest canonical state matching
      - geometric_only: Geometric composition specs from Layer 2 pipeline

    Args:
        params: 5D coordinates and prompt mode.

    Returns:
        str: JSON with prompt, vocabulary analysis, and composition breakdown.
    """
    coords = {
        "illusion_fidelity": params.illusion_fidelity,
        "tonal_register": params.tonal_register,
        "period_authenticity": params.period_authenticity,
        "theatrical_energy": params.theatrical_energy,
        "spatial_complexity": params.spatial_complexity
    }
    result = _generate_attractor_prompt(coords, params.mode)
    return json.dumps(result, indent=2)


@mcp.tool(
    name="get_horsemaning_server_info",
    annotations={
        "title": "Get Horsemaning Server Info",
        "readOnlyHint": True,
        "destructiveHint": False,
        "idempotentHint": True,
        "openWorldHint": False
    }
)
async def get_horsemaning_server_info() -> str:
    """Get comprehensive information about the horsemaning aesthetics MCP server.

    Returns server metadata, capabilities, domain taxonomy summary,
    Phase 2.6 rhythmic preset registry, and Phase 2.7 visualization
    vocabulary status.

    Returns:
        str: JSON with server info, capabilities, and domain statistics.
    """
    return json.dumps({
        "server": "horsemaning_aesthetics_mcp",
        "version": "2.7.0",
        "author": "Dal Marsters / Lushy Project",
        "description": (
            "Deterministic aesthetic enhancement for horsemaning photography — "
            "the 1920s novelty trick where two subjects create the illusion of "
            "a decapitated figure. Maps a 5D parameter space to explicit geometric "
            "composition specifications for image generation."
        ),
        "architecture": "Three-layer olog (taxonomy → composition → synthesis)",
        "parameter_space": {
            "dimensions": 5,
            "axes": {ax: f"[0.0, 1.0]" for ax in COORDINATE_AXES},
            "axes_semantics": {
                "illusion_fidelity": "0=obvious trick → 1=seamless decapitation illusion",
                "tonal_register": "0=playful comedic → 1=gothic macabre",
                "period_authenticity": "0=contemporary → 1=deeply 1920s accurate",
                "theatrical_energy": "0=static posed → 1=dynamic dramatic gesture",
                "spatial_complexity": "0=simple single divider → 1=multi-plane architecture"
            }
        },
        "taxonomy": {
            "visual_types": len(VISUAL_TYPES),
            "concealment_architectures": len(CONCEALMENT_ARCHITECTURES),
            "head_placements": len(HEAD_PLACEMENTS),
            "body_poses": len(BODY_POSES),
            "camera_framings": len(CAMERA_FRAMINGS),
            "period_aesthetics": len(PERIOD_AESTHETICS)
        },
        "phase_2_6_enhancements": {
            "rhythmic_presets": True,
            "total_presets": len(HORSEMANING_RHYTHMIC_PRESETS),
            "preset_periods": sorted(set(
                p["steps_per_cycle"] for p in HORSEMANING_RHYTHMIC_PRESETS.values()
            )),
            "presets": {
                key: {
                    "period": p["steps_per_cycle"],
                    "pattern": p["pattern"],
                    "states": f"{p['state_a']} ↔ {p['state_b']}"
                }
                for key, p in HORSEMANING_RHYTHMIC_PRESETS.items()
            },
            "oscillation_patterns": ["sinusoidal", "triangular", "square"],
            "forced_orbit_method": True,
            "zero_drift_guarantee": True
        },
        "phase_2_7_enhancements": {
            "attractor_visualization": True,
            "visual_vocabulary_types": len(HORSEMANING_VISUAL_VOCABULARY),
            "prompt_modes": ["composite", "vocabulary_only", "geometric_only"],
            "nearest_neighbor_matching": True,
            "keyword_blending": True
        },
        "tier_4d_integration": {
            "domain_id": "horsemaning",
            "domain_periods": [12, 16, 18, 20, 24],
            "canonical_states": len(CANONICAL_STATES),
            "ready_for_composition": True
        }
    }, indent=2)


# ═══════════════════════════════════════════════════════════════════
# SERVER ENTRY POINT
# ═══════════════════════════════════════════════════════════════════

# FastMCP Cloud: entry point returns server object
# Local: __main__ calls server.run()

if __name__ == "__main__":
    mcp.run()
