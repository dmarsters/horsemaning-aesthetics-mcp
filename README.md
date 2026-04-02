# Horsemaning Aesthetics MCP Server

Deterministic aesthetic enhancement for **horsemaning photography** — the 1920s novelty trick where two subjects collaborate to create the illusion of a decapitated figure. One person hides their head behind a surface while extending their body; a second person positions just their head nearby as if it has been separated.

Named after Washington Irving's Headless Horseman, the form enjoyed viral popularity in the 1920s and a resurgence around 2011.

## Architecture

Three-layer olog pattern following the standard MCP aesthetic server architecture:

| Layer | Function | Cost |
|-------|----------|------|
| **Layer 1 — Taxonomy** | Concealment architectures, head placements, body poses, camera framings, period aesthetics | Zero (deterministic dictionary lookup) |
| **Layer 2 — Composition** | 5D coordinate mapping → proximity scoring → element selection → geometric specification | Zero (deterministic computation) |
| **Layer 3 — Synthesis** | Prompt generation from composed geometric specs | Single LLM call (or direct output) |

## 5D Coordinate Space

All axes normalized 0.0–1.0:

| Axis | 0.0 | 1.0 |
|------|-----|-----|
| `illusion_fidelity` | Obvious trick, visible staging | Seamless decapitation illusion |
| `tonal_register` | Playful, comedic, lighthearted | Gothic, macabre, dramatic |
| `period_authenticity` | Contemporary digital aesthetic | Deeply 1920s period-accurate |
| `theatrical_energy` | Static, formally posed | Dynamic gesture, active motion |
| `spatial_complexity` | Simple single-divider setup | Multi-plane architectural staging |

## Taxonomy Domains

### Concealment Architectures (6)
How the body's neck/head junction is hidden — the structural core of the illusion.

- **Horizontal Divider** — table, counter, bench, low wall
- **Vertical Divider** — wall edge, door frame, column
- **Furniture Ensemble** — armchair back, sofa arm, stacked objects
- **Architectural Niche** — alcoves, window frames, staircases
- **Ground Plane** — lying in grass, floor-level, terrain changes
- **Layered Depth Planes** — foreground/midground/background parallax

### Head Placements (6)
Where the "severed" head appears relative to the body.

- **Resting on Surface** — table, shelf, mantle, ledge
- **Carried/Presented** — held at arm's length by body or third party
- **Platter/Serving** — Salome reference, head on dish or tray
- **Suspended Above** — floating, hanging, overhead shelf
- **Tucked Under Arm** — Headless Horseman canonical pose
- **Ground Adjacent** — rolled away, resting in grass

### Body Poses (6)
Posture of the headless figure — primary vehicle for theatrical energy.

- **Seated Casual** — reading, having tea, relaxed
- **Standing Formal** — hands clasped, dignified, at attention
- **Dramatic Gesture** — arms outstretched, swooning, melodramatic
- **Reclining Languid** — chaise, pre-Raphaelite echo, draped
- **Active Motion** — walking, dancing, mid-action
- **Contemplative Seated** — thinker pose, hand raised toward empty neck

### Camera Framings (6)
Virtual camera positioning optimized per concealment and pose type.

- **Medium Shot Classic** — standard framing, 50mm equivalent
- **Wide Establishing** — full environment, 28–35mm
- **Low Angle Heroic** — below subject, dramatic silhouette
- **Overhead Tableau** — bird's eye, bodies as graphic elements
- **Tight Junction Close-up** — scrutinizing the concealment boundary
- **Dutch Angle Uncanny** — tilted, disorienting surrealism

### Period Aesthetics (6)
Photographic era, color science, texture, and environmental styling.

- **Authentic 1920s** — sepia/silver gelatin, period dress, formal staging
- **Victorian Precursor** — spirit photography, wet plate, ethereal
- **Mid-Century Humor** — Kodachrome warmth, snapshot, family album
- **Contemporary Crisp** — clean digital, high dynamic range
- **Gothic Revival** — chiaroscuro, candlelight, stone architecture
- **Surrealist Art** — Magritte influence, hyperreal impossible spaces

## Visual Type Presets (8)

Pre-composed 5D coordinate states spanning the full aesthetic range:

| Preset | Fidelity | Tone | Period | Energy | Complexity |
|--------|----------|------|--------|--------|------------|
| Parlor Prank | 0.80 | 0.20 | 0.90 | 0.20 | 0.40 |
| Gothic Tableau | 0.70 | 0.90 | 0.50 | 0.80 | 0.70 |
| Garden Party Gag | 0.60 | 0.10 | 0.70 | 0.30 | 0.30 |
| Headless Horseman | 0.90 | 0.80 | 0.40 | 0.90 | 0.50 |
| Surreal Dislocation | 0.50 | 0.60 | 0.20 | 0.30 | 0.90 |
| Snapshot Hijinks | 0.40 | 0.05 | 0.60 | 0.50 | 0.20 |
| Spirit Photograph | 0.60 | 0.70 | 0.85 | 0.40 | 0.60 |
| Architectural Impossibility | 0.85 | 0.40 | 0.30 | 0.20 | 1.00 |

## Tools (11)

| Tool | Purpose |
|------|---------|
| `get_horsemaning_visual_types` | List all canonical visual types with coordinates and keywords |
| `get_horsemaning_coordinates` | Extract 5D coordinates for a named visual type |
| `generate_horsemaning_composition` | Map 5D coordinates → full compositional specification |
| `generate_horsemaning_prompt` | Generate image-gen-ready prompt with explicit geometric specs |
| `compute_horsemaning_trajectory` | Smoothstep interpolation between two aesthetic states |
| `search_horsemaning_aesthetics` | Keyword search across all taxonomy domains |
| `list_concealment_architectures` | Browse concealment types with geometric specs |
| `list_head_placements` | Browse head placement options with tonal ranges |
| `list_body_poses` | Browse body poses with energy levels |
| `list_camera_framings` | Browse camera framings with optimal pairings |
| `list_period_aesthetics` | Browse period aesthetics with texture specs |

## Prompt Output Philosophy

Generated prompts use **explicit geometric specifications** rather than suggestive descriptions:

```
Torso at 15-45° lean from vertical, one or both arms extended beyond shoulder width
Head center of mass supported by horizontal surface, chin tilted 10-25° from horizontal
Camera at subject chest height, 2-3m distance, both elements within central 70% of frame
```

This approach gives text-to-image systems concrete spatial parameters to optimize against.

## Deployment

**FastMCP Cloud:**

Entry point: `horsemaning_aesthetics_mcp.py:mcp`

The server returns the `mcp` object — cloud handles the event loop. Empty dependencies in `pyproject.toml` since `fastmcp` is provided by the platform.

**Local:**

```bash
python horsemaning_aesthetics_mcp.py
```

Runs via stdio transport.

## Integration

Designed for the standard prompt enhancer pipeline:

```
Claude → intent JSON → MCP coordinate mapping → deterministic composition → prompt output
```

Creative intent extraction (Claude) stays separate from taxonomy mapping (this server). The server's deterministic layers handle element selection and geometric specification at zero inference cost.
