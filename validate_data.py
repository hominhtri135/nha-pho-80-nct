#!/usr/bin/env python3
"""Deterministic validator for 80 NCT PA1 & PA2 architectural core data (Schema v2.0).

Implements all 11 verification checks from locked_schema_spec.md Section 5 using
Python 3 standard library only:
  1. Required files, 3-part Vietnamese doc check, SHA-256 visual canon & site parity
  2. 5-tier provenance integrity & PA2 Tang Mai omitted-cote guard
  3. Blind party wall 0-openings guard (Axis A & Axis B)
  4. Asset room containment, Z-bounds & wall/column collision
  5. Clockwise perimeter segments & VIRTUAL_OPEN_BOUNDARY open-plan check
  6. Cross-floor vertical alignment (stairs, slab voids & roof skylight covers)
  7. Anchor-First camera DAG acyclicity, max_dag_depth <= 2 & parent landmarks
  8. Camera sensor (3:2, >=24mm), eye-level & street-corridor Y bounds
  9. Sutherland-Hodgman near-plane clip, 3D frustum, L/C/R cross-product & neighbor checks
 10. 3D Z-interval ray-wall occlusion, OPEN_90 door-blade & cross-floor void checks
 11. Site photo directives, verbatim frozen_visual_descriptor & camera_map PNG bounds
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import re
import struct
import sys
from collections import defaultdict, deque
from pathlib import Path
from typing import Any

ALLOWED_PROVENANCE = {
    "CAD_FACT",
    "CAD_DERIVED",
    "SITE_PHOTO_FACT",
    "USER_SITE_REQUIREMENT",
    "VISUAL_CANON_LOCK",
}

EXTERIOR_SHOT_SCOPES = {"EXTERIOR", "YARD_SEMI_OUTDOOR", "ROOF_OBLIQUE"}
OPEN_RENDER_STATES = {"OPEN_90", "SLIDING_OPEN", "ALWAYS_OPEN"}
TRANSPARENT_OPENING_KINDS = {"ARCHWAY", "SLIDING_GLASS", "WINDOW", "SLIDING_WINDOW_INTERIOR"}
DEFAULT_CALIBRATION_PATH = Path(
    "/home/chot-nhanh/.gemini/antigravity/brain/0e065fab-d9e9-4c75-94ea-9e92fb4985a5/scratch/plan_pixel_calibration.json"
)
DEFAULT_SHARED_CANON_PATH = Path(
    "/home/chot-nhanh/.gemini/antigravity/brain/0e065fab-d9e9-4c75-94ea-9e92fb4985a5/scratch/shared_visual_canon.json"
)


class ValidationReport:
    """Collects deterministic errors and warnings during validation."""

    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def err(self, scope: str, msg: str) -> None:
        self.errors.append(f"[ERROR][{scope}] {msg}")

    def warn(self, scope: str, msg: str) -> None:
        self.warnings.append(f"[WARN][{scope}] {msg}")


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def png_dimensions(path: Path) -> tuple[int, int]:
    data = path.read_bytes()
    if len(data) < 24 or data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError(f"Invalid PNG header: {path}")
    width, height = struct.unpack(">II", data[16:24])
    return width, height


def norm_ws(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip().lower()


def vec_norm2(dx: float, dy: float) -> tuple[float, float]:
    length = math.hypot(dx, dy)
    if length < 1e-9:
        return (0.0, 0.0)
    return (dx / length, dy / length)


def signed_area(poly: list[list[float]]) -> float:
    area = 0.0
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        area += x1 * y2 - x2 * y1
    return 0.5 * area


def point_in_poly(px: float, py: float, poly: list[list[float]], tol: float = 0.0) -> bool:
    """Ray-casting point-in-polygon with boundary edge tolerance in mm."""
    n = len(poly)
    if n < 3:
        return False
    # First check distance to polygon edges for boundary/flush tolerance
    if tol > 0.0:
        for i in range(n):
            ax, ay = poly[i]
            bx, by = poly[(i + 1) % n]
            abx, aby = bx - ax, by - ay
            ab2 = abx * abx + aby * aby
            if ab2 < 1e-9:
                if math.hypot(px - ax, py - ay) <= tol:
                    return True
            else:
                t = max(0.0, min(1.0, ((px - ax) * abx + (py - ay) * aby) / ab2))
                cx, cy = ax + t * abx, ay + t * aby
                if math.hypot(px - cx, py - cy) <= tol:
                    return True
    inside = False
    j = n - 1
    for i in range(n):
        xi, yi = poly[i]
        xj, yj = poly[j]
        if ((yi > py) != (yj > py)) and (px < (xj - xi) * (py - yi) / ((yj - yi) or 1e-12) + xi):
            inside = not inside
        j = i
    return inside


def poly_bbox(poly: list[list[float]]) -> tuple[float, float, float, float]:
    xs = [p[0] for p in poly]
    ys = [p[1] for p in poly]
    return min(xs), min(ys), max(xs), max(ys)


def seg_intersect_2d(
    p1: tuple[float, float],
    p2: tuple[float, float],
    q1: tuple[float, float],
    q2: tuple[float, float],
    eps: float = 1e-6,
) -> tuple[float, float, float, float] | None:
    """Returns (t_p, u_q, ix, iy) where p(t)=p1+t*(p2-p1), t in (eps, 1-eps), u in [0,1]."""
    rx, ry = p2[0] - p1[0], p2[1] - p1[1]
    sx, sy = q2[0] - q1[0], q2[1] - q1[1]
    denom = rx * sy - ry * sx
    if abs(denom) < 1e-9:
        return None
    qpx, qpy = q1[0] - p1[0], q1[1] - p1[1]
    t = (qpx * sy - qpy * sx) / denom
    u = (qpx * ry - qpy * rx) / denom
    if eps < t < 1.0 - eps and -eps <= u <= 1.0 + eps:
        return t, u, p1[0] + t * rx, p1[1] + t * ry
    return None


def poly_edges(poly: list[list[float]]) -> list[tuple[tuple[float, float], tuple[float, float]]]:
    n = len(poly)
    return [((poly[i][0], poly[i][1]), (poly[(i + 1) % n][0], poly[(i + 1) % n][1])) for i in range(n)]


def clip_poly_near_plane_2d(
    poly: list[tuple[float, float]],
    cam_xy: tuple[float, float],
    fwd_xy: tuple[float, float],
    near_dist: float = 100.0,
) -> list[tuple[float, float]]:
    """Sutherland-Hodgman clip of 2D polygon against dot(p - cam, fwd) >= near_dist."""
    if not poly:
        return []

    def sd(p: tuple[float, float]) -> float:
        return (p[0] - cam_xy[0]) * fwd_xy[0] + (p[1] - cam_xy[1]) * fwd_xy[1] - near_dist

    out: list[tuple[float, float]] = []
    n = len(poly)
    for i in range(n):
        cur = poly[i]
        nxt = poly[(i + 1) % n]
        dc, dn = sd(cur), sd(nxt)
        if dc >= 0:
            out.append(cur)
            if dn < 0:
                t = dc / (dc - dn)
                out.append((cur[0] + t * (nxt[0] - cur[0]), cur[1] + t * (nxt[1] - cur[1])))
        elif dn >= 0:
            t = dc / (dc - dn)
            out.append((cur[0] + t * (nxt[0] - cur[0]), cur[1] + t * (nxt[1] - cur[1])))
    return out


def clip_3d_bbox_near_plane(
    bbox: list[float],
    cam_xy: tuple[float, float],
    fwd_xy: tuple[float, float],
    near_dist: float = 100.0,
) -> list[tuple[float, float, float]]:
    """Clips all 12 edges of an axis-aligned 3D bbox against dot(p_xy - cam_xy, fwd_xy) >= near_dist."""
    xmin, ymin, zmin, xmax, ymax, zmax = bbox
    corners = [
        (x, y, z)
        for x in (xmin, xmax)
        for y in (ymin, ymax)
        for z in (zmin, zmax)
    ]
    edges = [
        (0, 1), (2, 3), (4, 5), (6, 7),
        (0, 2), (1, 3), (4, 6), (5, 7),
        (0, 4), (1, 5), (2, 6), (3, 7),
    ]

    def sd(p: tuple[float, float, float]) -> float:
        return (p[0] - cam_xy[0]) * fwd_xy[0] + (p[1] - cam_xy[1]) * fwd_xy[1] - near_dist

    pts: list[tuple[float, float, float]] = [p for p in corners if sd(p) >= 0]
    for i, j in edges:
        a, b = corners[i], corners[j]
        da, db = sd(a), sd(b)
        if (da >= 0) != (db >= 0):
            t = da / (da - db)
            pts.append((a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]), a[2] + t * (b[2] - a[2])))
    return pts


def bearing_deg_2d(
    cam_xy: tuple[float, float], fwd_xy: tuple[float, float], pt_xy: tuple[float, float]
) -> float:
    dx, dy = vec_norm2(pt_xy[0] - cam_xy[0], pt_xy[1] - cam_xy[1])
    dot_v = fwd_xy[0] * dx + fwd_xy[1] * dy
    cross_z = fwd_xy[0] * dy - fwd_xy[1] * dx
    return math.degrees(math.atan2(cross_z, dot_v))


def check_provenance_tree(obj: Any, path: str, scope: str, rep: ValidationReport) -> None:
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k == "provenance" or k.endswith("_provenance"):
                if isinstance(v, dict):
                    tag = v.get("tag")
                    if tag not in ALLOWED_PROVENANCE:
                        rep.err(scope, f"{path}.{k}.tag='{tag}' invalid; allowed={sorted(ALLOWED_PROVENANCE)}")
                    if not str(v.get("source_ref", "")).strip():
                        rep.err(scope, f"{path}.{k}.source_ref must be non-empty")
                elif isinstance(v, str):
                    if v not in ALLOWED_PROVENANCE:
                        rep.err(scope, f"{path}.{k}='{v}' invalid; allowed={sorted(ALLOWED_PROVENANCE)}")
                else:
                    rep.err(scope, f"{path}.{k} must be dict or provenance string")
            else:
                check_provenance_tree(v, f"{path}.{k}", scope, rep)
    elif isinstance(obj, list):
        for idx, item in enumerate(obj):
            check_provenance_tree(item, f"{path}[{idx}]", scope, rep)


def validate_option(
    option_dir: Path,
    calibration: dict[str, Any] | None,
    shared_canon_sha: str | None,
    rep: ValidationReport,
) -> tuple[str | None, dict[str, Any] | None]:
    scope = option_dir.name
    required_files = [
        "00_TONG_QUAN_CHO_CHU_NHA.md",
        "01_master_geometry.json",
        "02_furniture_and_fixtures.json",
        "03_visual_canon_materials.json",
        "04_floors/tret.json",
        "04_floors/lau_1.json",
        "04_floors/tang_mai.json",
        "05_camera_shots.json",
        "06_cad_notes_and_gaps.md",
        "07_site_context_real_world.json",
        "references/plan_tret.png",
        "references/plan_lau_1.png",
        "references/plan_tang_mai.png",
        "references/site_satellite_80nct.jpg",
        "references/site_streetview_80nct.jpg",
        "references/camera_map_tret.png",
        "references/camera_map_lau_1.png",
        "references/camera_map_tang_mai.png",
    ]
    missing = [rel for rel in required_files if not (option_dir / rel).is_file()]
    if missing:
        rep.err(scope, f"Missing required files: {missing}")
        return None, None

    # 1. Visual canon SHA-256 & 3-part homeowner doc check
    canon_sha = sha256_file(option_dir / "03_visual_canon_materials.json")
    if shared_canon_sha and canon_sha != shared_canon_sha:
        rep.err(scope, f"03_visual_canon_materials.json SHA-256 ({canon_sha[:12]}) != locked shared_visual_canon.json ({shared_canon_sha[:12]})")

    doc_vi = (option_dir / "00_TONG_QUAN_CHO_CHU_NHA.md").read_text(encoding="utf-8")
    if not (re.search(r"phần\s*1|cố định", doc_vi, re.I)
            and re.search(r"phần\s*2|giả định|tùy chỉnh", doc_vi, re.I)
            and re.search(r"phần\s*3|chưa có|thiếu sót|hồ sơ cơ sở", doc_vi, re.I)):
        rep.err(scope, "00_TONG_QUAN_CHO_CHU_NHA.md missing mandatory 3-part structure (Cố định CAD / Giả định tùy chỉnh / Chưa có trong HSTK Cơ sở)")

    try:
        geom = json.loads((option_dir / "01_master_geometry.json").read_text(encoding="utf-8"))
        assets_doc = json.loads((option_dir / "02_furniture_and_fixtures.json").read_text(encoding="utf-8"))
        canon = json.loads((option_dir / "03_visual_canon_materials.json").read_text(encoding="utf-8"))
        floors = {
            fl: json.loads((option_dir / f"04_floors/{fl}.json").read_text(encoding="utf-8"))
            for fl in ("tret", "lau_1", "tang_mai")
        }
        shots_doc = json.loads((option_dir / "05_camera_shots.json").read_text(encoding="utf-8"))
        site_ctx = json.loads((option_dir / "07_site_context_real_world.json").read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        rep.err(scope, f"JSON parse error: {exc}")
        return canon_sha, None

    # 2. Provenance Integrity & PA2 Tang Mai Guard
    check_provenance_tree(geom, "01", scope, rep)
    check_provenance_tree(assets_doc, "02", scope, rep)
    check_provenance_tree(site_ctx, "07", scope, rep)

    for grp in ("walls", "columns", "openings", "vertical_voids", "stairs", "rooms"):
        for idx, item in enumerate(geom.get(grp, [])):
            if "xy_provenance" not in item or "z_provenance" not in item:
                rep.err(scope, f"01.{grp}[{idx}] missing split xy_provenance and/or z_provenance")
    for idx, asset in enumerate(assets_doc.get("assets", [])):
        if "xy_provenance" not in asset or "z_provenance" not in asset:
            rep.err(scope, f"02.assets[{idx}] ({asset.get('asset_id')}) missing xy_provenance and/or z_provenance")

    option_id = geom.get("option_id", "")
    tang_mai_lvl = geom.get("levels", {}).get("tang_mai", {})
    if option_id == "PA2" or scope == "phuong-an-2":
        tm_tag = tang_mai_lvl.get("z_provenance", {}).get("tag")
        if tm_tag != "VISUAL_CANON_LOCK":
            rep.err(scope, f"PA2 levels.tang_mai.z_provenance.tag must be 'VISUAL_CANON_LOCK' (got '{tm_tag}'); PA2 CAD omits roof cote")

    # Build lookup indexes
    rooms_by_id: dict[str, dict[str, Any]] = {r["room_id"]: r for r in geom.get("rooms", [])}
    walls_by_id: dict[str, dict[str, Any]] = {w["wall_id"]: w for w in geom.get("walls", [])}
    openings_by_id: dict[str, dict[str, Any]] = {o["opening_id"]: o for o in geom.get("openings", [])}
    columns_by_id: dict[str, dict[str, Any]] = {c["column_id"]: c for c in geom.get("columns", [])}
    voids_by_id: dict[str, dict[str, Any]] = {v["void_id"]: v for v in geom.get("vertical_voids", [])}
    stairs_by_id: dict[str, dict[str, Any]] = {s["stair_id"]: s for s in geom.get("stairs", [])}
    assets_by_id: dict[str, dict[str, Any]] = {a["asset_id"]: a for a in assets_doc.get("assets", [])}

    # 3. Blind Party Wall Guard (Axis A & Axis B)
    blind_wall_ids = set()
    for w in geom.get("walls", []):
        wid = w["wall_id"]
        if w.get("is_blind_party_wall"):
            blind_wall_ids.add(wid)
            if w.get("allow_openings", False):
                rep.err(scope, f"Blind party wall {wid} has allow_openings=true")
        elif w.get("floor_id") in {"tret", "lau_1"} and w.get("cad_side_tag") in {"AXIS_A_PARTY", "AXIS_B_PARTY"}:
            rep.err(scope, f"Wall {wid} on {w.get('cad_side_tag')} must have is_blind_party_wall=true")

    for op in geom.get("openings", []):
        if op.get("host_wall_id") in blind_wall_ids:
            rep.err(scope, f"Opening {op['opening_id']} illegally placed on blind party wall {op['host_wall_id']}")
        if op.get("render_state") not in (OPEN_RENDER_STATES | {"CLOSED"}):
            rep.err(scope, f"Opening {op['opening_id']} invalid render_state '{op.get('render_state')}'")
        if op.get("kind", "").startswith("DOOR") and op.get("render_state") == "OPEN_90" and not op.get("leaves"):
            rep.err(scope, f"Hinged opening {op['opening_id']} with render_state=OPEN_90 must define leaves[]")

    # 4. Asset Containment, Z-Bounds & Collision
    for a in assets_doc.get("assets", []):
        aid = a["asset_id"]
        fl = a["floor_id"]
        hrid = a["host_room_id"]
        if hrid not in rooms_by_id:
            rep.err(scope, f"Asset {aid} host_room_id '{hrid}' not found in 01.rooms")
            continue
        room = rooms_by_id[hrid]
        if room["floor_id"] != fl:
            rep.err(scope, f"Asset {aid} floor_id '{fl}' != host room '{hrid}' floor '{room['floor_id']}'")
        bbox = a["bbox_mm"]
        if len(bbox) != 6 or bbox[0] >= bbox[3] or bbox[1] >= bbox[4] or bbox[2] >= bbox[5]:
            rep.err(scope, f"Asset {aid} invalid bbox_mm {bbox}")
            continue
        xmin, ymin, zmin, xmax, ymax, zmax = bbox
        ac = a["anchor_center_mm"]
        if not (xmin - 5 <= ac[0] <= xmax + 5 and ymin - 5 <= ac[1] <= ymax + 5 and zmin - 5 <= ac[2] <= zmax + 5):
            rep.err(scope, f"Asset {aid} anchor_center_mm {ac} outside bbox_mm {bbox}")

        rpoly = room["polygon_xy_mm"]
        if not point_in_poly(ac[0], ac[1], rpoly, tol=30.0):
            rep.err(scope, f"Asset {aid} center ({ac[0]}, {ac[1]}) outside host room {hrid} polygon")
        # Check shrunk XY corners (25mm margin for wall-flush furniture/curtains)
        inset = min(25.0, (xmax - xmin) * 0.2, (ymax - ymin) * 0.2)
        reported_oob = False
        for cx in (xmin + inset, xmax - inset):
            for cy in (ymin + inset, ymax - inset):
                if not point_in_poly(cx, cy, rpoly, tol=30.0):
                    rep.err(scope, f"Asset {aid} corner ({cx:.1f}, {cy:.1f}) extends outside host room {hrid} polygon")
                    reported_oob = True
                    break
            if reported_oob:
                break

        local_fl_z = room.get("local_floor_z_mm")
        if local_fl_z is not None and zmin < local_fl_z - 15:
            rep.err(scope, f"Asset {aid} zmin={zmin} below room {hrid} local_floor_z_mm={local_fl_z}")
        if not room.get("is_outdoor", False):
            ceil_z = room.get("ceiling_z_mm")
            if room.get("sloped_soffit_range_z_mm"):
                ceil_z = max(room["sloped_soffit_range_z_mm"])
            if ceil_z is not None and zmax > ceil_z + 50:
                rep.err(scope, f"Asset {aid} zmax={zmax} exceeds indoor room {hrid} ceiling_z_mm={ceil_z}")

        # Collision with solid walls & columns (15mm flush tolerance)
        c_margin = 15.0
        ax0, ay0, ax1, ay1 = xmin + c_margin, ymin + c_margin, xmax - c_margin, ymax - c_margin
        if ax0 < ax1 and ay0 < ay1:
            for col in geom.get("columns", []):
                if fl not in col.get("floors_spanned", [fl]):
                    continue
                cx, cy = col["center_xy_mm"]
                cw, ch = col["size_xy_mm"]
                if ax0 < cx + cw / 2 and ax1 > cx - cw / 2 and ay0 < cy + ch / 2 and ay1 > cy - ch / 2:
                    rep.err(scope, f"Asset {aid} collides with structural column {col['column_id']}")
            for w in geom.get("walls", []):
                if w["floor_id"] != fl or w["wall_id"] == a.get("host_wall_id"):
                    continue
                if zmax <= w["z_min_mm"] + 20 or zmin >= w["z_max_mm"] - 20:
                    continue
                wx0, wy0, wx1, wy1 = poly_bbox(w["polygon_xy_mm"])
                if ax0 < wx1 and ax1 > wx0 and ay0 < wy1 and ay1 > wy0:
                    wpoly = w["polygon_xy_mm"]
                    test_pts = [
                        ((ax0 + ax1) / 2, (ay0 + ay1) / 2),
                        (ax0, ay0), (ax1, ay0), (ax1, ay1), (ax0, ay1),
                    ]
                    abox_edges = poly_edges([[ax0, ay0], [ax1, ay0], [ax1, ay1], [ax0, ay1]])
                    w_edges = poly_edges(wpoly)
                    if any(point_in_poly(px, py, wpoly, tol=0.0) for px, py in test_pts) or any(
                        seg_intersect_2d(p1, p2, q1, q2) is not None for p1, p2 in abox_edges for q1, q2 in w_edges
                    ):
                        rep.err(scope, f"Asset {aid} penetrates solid wall {w['wall_id']}")

    # 5. Clockwise Perimeter Segments (04_floors/*.json)
    for fl, fdoc in floors.items():
        rmap = fdoc.get("room_elevation_maps", {})
        for rid, room in rooms_by_id.items():
            if room["floor_id"] == fl and rid not in rmap:
                rep.err(scope, f"04_floors/{fl}.json missing room_elevation_maps entry for {rid}")
        for rid, rinfo in rmap.items():
            segs = rinfo.get("perimeter_segments_clockwise", [])
            if len(segs) < 3:
                rep.err(scope, f"04_floors/{fl}.json room {rid} perimeter_segments_clockwise has < 3 segments")
                continue
            pts = [s["start_xy_mm"] for s in segs]
            if signed_area(pts) >= 0:
                rep.err(scope, f"04_floors/{fl}.json room {rid} perimeter_segments_clockwise is NOT clockwise (signed_area={signed_area(pts):.1f})")
            for idx, s in enumerate(segs):
                nxt = segs[(idx + 1) % len(segs)]
                if math.hypot(s["end_xy_mm"][0] - nxt["start_xy_mm"][0], s["end_xy_mm"][1] - nxt["start_xy_mm"][1]) > 10.0:
                    rep.err(scope, f"04_floors/{fl}.json room {rid} segment {s['segment_id']} disconnected from next segment")
                if s.get("is_blind_party_wall"):
                    for el in s.get("elements_left_to_right", []):
                        if el.get("kind") == "OPENING":
                            rep.err(scope, f"04_floors/{fl}.json blind segment {s['segment_id']} lists OPENING {el.get('ref_id')}")
                if s.get("boundary_kind") == "VIRTUAL_OPEN_BOUNDARY" and s.get("wall_id") is not None:
                    rep.err(scope, f"04_floors/{fl}.json VIRTUAL_OPEN_BOUNDARY {s['segment_id']} must have wall_id=null")
                slen = s["length_mm"]
                for el in s.get("elements_left_to_right", []):
                    if el["offset_start_mm"] < -5 or el["offset_end_mm"] > slen + 5 or el["offset_start_mm"] >= el["offset_end_mm"]:
                        rep.err(scope, f"04_floors/{fl}.json segment {s['segment_id']} element {el.get('ref_id')} out of [0, {slen}] bounds")

    # 6. Cross-Floor Vertical Alignment
    for fl, fdoc in floors.items():
        for vc in fdoc.get("vertical_couplings", []):
            slab_poly = vc.get("slab_opening_polygon_xy_mm") or vc.get("alignment_polygon_xy_mm")
            cover_poly = vc.get("roof_skylight_cover_polygon_xy_mm")
            if cover_poly and slab_poly:
                s0, s1, s2, s3 = poly_bbox(slab_poly)
                c0, c1, c2, c3 = poly_bbox(cover_poly)
                if c2 < s0 or c0 > s2 or c3 < s1 or c1 > s3:
                    rep.err(scope, f"04_floors/{fl}.json vertical_coupling {vc['coupling_id']} skylight cover does not overlap slab void")
            elif vc.get("kind") in {"THONG_TANG", "GIENG_TROI", "STAIR"} and slab_poly:
                other_fl = vc.get("other_floor_id")
                if other_fl in floors:
                    # Confirm matching void/stair exists within 25mm on paired floors
                    sbox = poly_bbox(slab_poly)
                    matched = False
                    for ovc in floors[other_fl].get("vertical_couplings", []):
                        opoly = ovc.get("slab_opening_polygon_xy_mm") or ovc.get("alignment_polygon_xy_mm")
                        if opoly and ovc.get("kind") == vc.get("kind"):
                            obox = poly_bbox(opoly)
                            if max(abs(a - b) for a, b in zip(sbox, obox)) <= 25.0:
                                matched = True
                                break
                    if not matched:
                        rep.err(scope, f"04_floors/{fl}.json vertical_coupling {vc['coupling_id']} lacks <=25mm aligned partner on {other_fl}")

    # 7. Camera Shots Count, DAG Acyclicity & Parent Landmarks
    shots = shots_doc.get("shots", [])
    shots_by_id: dict[str, dict[str, Any]] = {}
    counts_by_floor: dict[str, int] = defaultdict(int)
    orders_seen: set[int] = set()
    for s in shots:
        sid = s["shot_id"]
        shots_by_id[sid] = s
        counts_by_floor[s["floor_id"]] += 1
        gord = s.get("generation_order")
        if not isinstance(gord, int) or gord <= 0 or gord in orders_seen:
            rep.err(scope, f"Shot {sid} invalid or duplicate generation_order={gord}")
        else:
            orders_seen.add(gord)

    for fl in ("tret", "lau_1", "tang_mai"):
        if counts_by_floor[fl] < 5:
            rep.err(scope, f"Floor '{fl}' has {counts_by_floor[fl]} shots (minimum required: 5)")

    # Topological DAG & depth check
    indeg: dict[str, int] = {sid: 0 for sid in shots_by_id}
    children: dict[str, list[str]] = defaultdict(list)
    for sid, s in shots_by_id.items():
        deps = list(s.get("depends_on_shots", []))
        anc = s.get("anchor_shot_id")
        if s.get("dag_depth", 0) == 0:
            if anc is not None or deps:
                rep.err(scope, f"Tier-0 shot {sid} must have anchor_shot_id=null and empty depends_on_shots")
        else:
            if not anc or anc not in shots_by_id:
                rep.err(scope, f"Shot {sid} (dag_depth={s.get('dag_depth')}) missing valid anchor_shot_id='{anc}'")
            if anc and anc not in deps:
                deps.append(anc)
        for d in deps:
            if d not in shots_by_id:
                rep.err(scope, f"Shot {sid} depends on unknown shot '{d}'")
                continue
            if shots_by_id[d].get("generation_order", 0) >= s.get("generation_order", 0):
                rep.err(scope, f"Shot {sid} generation_order <= dependency {d}")
            indeg[sid] += 1
            children[d].append(sid)

    q = deque([sid for sid, deg in indeg.items() if deg == 0])
    computed_depth = {sid: 0 for sid in q}
    visited = 0
    while q:
        u = q.popleft()
        visited += 1
        for v in children[u]:
            computed_depth[v] = max(computed_depth.get(v, 0), computed_depth[u] + 1)
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)
    if visited != len(shots_by_id):
        rep.err(scope, "05_camera_shots.json contains a dependency cycle!")

    def shot_landmarks(shot_obj: dict[str, Any]) -> set[str]:
        lms = set(shot_obj.get("visible_asset_ids", []))
        for zone in ("left_frame", "center_frame", "right_frame"):
            for it in shot_obj.get(zone, []):
                lms.add(it["ref_id"])
        for bg in shot_obj.get("background_through_openings", []):
            if bg.get("via_id"):
                lms.add(bg["via_id"])
            for r in bg.get("visible_ref_ids", []):
                lms.add(r)
        return lms

    for sid, s in shots_by_id.items():
        d_val = s.get("dag_depth")
        if sid in computed_depth and d_val != computed_depth[sid]:
            rep.err(scope, f"Shot {sid} dag_depth={d_val} != computed DAG depth {computed_depth[sid]}")
        if isinstance(d_val, int) and d_val > 2:
            rep.err(scope, f"Shot {sid} dag_depth={d_val} exceeds max_dag_depth=2")
        if d_val and d_val > 0 and s.get("anchor_shot_id") in shots_by_id:
            shared = s.get("shared_landmarks_with_parent", [])
            if not shared:
                rep.err(scope, f"Shot {sid} must declare >= 1 shared_landmarks_with_parent")
            else:
                parent_lms = shot_landmarks(shots_by_id[s["anchor_shot_id"]])
                child_lms = shot_landmarks(s)
                for lm in shared:
                    if lm not in parent_lms or lm not in child_lms:
                        rep.err(scope, f"Shot {sid} shared_landmark '{lm}' not visible in both child and parent {s['anchor_shot_id']}")

    # Pre-build occlusion walls & OPEN_90 blades per floor
    walls_by_floor: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for w in geom.get("walls", []):
        walls_by_floor[w["floor_id"]].append(w)
    openings_by_wall: dict[str, list[dict[str, Any]]] = defaultdict(list)
    door_blades_by_floor: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for op in geom.get("openings", []):
        openings_by_wall[op["host_wall_id"]].append(op)
        if op.get("render_state") == "OPEN_90" and not op.get("is_transparent_when_closed", False):
            for leaf in op.get("leaves", []):
                hx, hy = leaf["hinge_xy_mm"]
                lw = leaf["leaf_width_mm"]
                ox, oy = leaf["open_leaf_dir_xy"]
                door_blades_by_floor[op["floor_id"]].append({
                    "opening_id": op["opening_id"],
                    "p1": (hx, hy),
                    "p2": (hx + lw * ox, hy + lw * oy),
                    "z_min_mm": op["sill_z_mm"],
                    "z_max_mm": op["lintel_z_mm"],
                })

    # 8, 9, 10, 11. Per-Shot Camera Math, Frustum, L/C/R, Occlusion, Site & Map Checks
    parapet_top_z = canon.get("assumed_architectural_z_heights_mm", {}).get("slab_and_ceiling", {}).get("tang_mai_parapet_top_z_mm", 8600)
    for s in shots:
        sid = s["shot_id"]
        fl = s["floor_id"]
        scope_tag = s.get("shot_scope")
        cam = s["camera_pos_mm"]
        tgt = s["target_pos_mm"]
        cx, cy, cz = cam
        tx, ty, tz = tgt
        fwd_xy = vec_norm2(tx - cx, ty - cy)
        if fwd_xy == (0.0, 0.0):
            rep.err(scope, f"Shot {sid} camera_pos_mm == target_pos_mm in XY")
            continue

        lens = s.get("lens_mm_equiv", 0.0)
        hfov = s.get("hfov_deg", 0.0)
        vfov = s.get("vfov_deg", 0.0)
        pitch = s.get("pitch_deg", 0.0)
        if lens < 24.0:
            rep.err(scope, f"Shot {sid} lens_mm_equiv={lens} < 24mm minimum")
        if s.get("aspect_ratio") != "3:2":
            rep.err(scope, f"Shot {sid} aspect_ratio='{s.get('aspect_ratio')}' must be '3:2'")
        exp_hfov = math.degrees(2.0 * math.atan(18.0 / max(lens, 1.0)))
        exp_vfov = math.degrees(2.0 * math.atan(math.tan(math.radians(hfov) / 2.0) / 1.5))
        exp_pitch = math.degrees(math.atan2(tz - cz, math.hypot(tx - cx, ty - cy)))
        if abs(hfov - exp_hfov) > 0.5:
            rep.err(scope, f"Shot {sid} hfov_deg={hfov:.2f} differs from 3:2 lens {lens}mm ({exp_hfov:.2f})")
        if abs(vfov - exp_vfov) > 0.5:
            rep.err(scope, f"Shot {sid} vfov_deg={vfov:.2f} differs from 3:2 aspect ({exp_vfov:.2f})")
        if abs(pitch - exp_pitch) > 0.5:
            rep.err(scope, f"Shot {sid} pitch_deg={pitch:.2f} != computed {exp_pitch:.2f}")

        cam_room_id = s.get("camera_room_id")
        if scope_tag != "ROOF_OBLIQUE" and cam_room_id != "EXTERIOR_AERIAL":
            lfz = s.get("local_floor_z_mm")
            if lfz is None:
                rep.err(scope, f"Shot {sid} non-oblique camera missing local_floor_z_mm")
            elif abs(cz - (lfz + 1500)) > 10:
                rep.err(scope, f"Shot {sid} eye Z={cz} != local_floor_z_mm+1500 ({lfz + 1500})")
            if cam_room_id in rooms_by_id and rooms_by_id[cam_room_id].get("local_floor_z_mm") is not None:
                if abs(lfz - rooms_by_id[cam_room_id]["local_floor_z_mm"]) > 5:
                    rep.err(scope, f"Shot {sid} local_floor_z_mm={lfz} != room {cam_room_id} cote")

        if cx > 14000 and cz < parapet_top_z and not (0.0 <= cy <= 5050.0):
            rep.err(scope, f"Shot {sid} front/exterior camera below roof Z={cz} must stay in street corridor Y in [0, 5050] (got Y={cy})")

        # Camera-in-Object Collision Guard (solid walls outside openings, columns, tall/waist-high assets)
        if cam_room_id != "EXTERIOR_AERIAL":
            for w in walls_by_floor.get(fl, []):
                if w["z_min_mm"] <= cz <= w["z_max_mm"] and point_in_poly(cx, cy, w["polygon_xy_mm"], tol=0.0):
                    in_open_op = any(
                        op["sill_z_mm"] <= cz <= op["lintel_z_mm"]
                        and (op["render_state"] in OPEN_RENDER_STATES or op.get("is_transparent_when_closed"))
                        and math.hypot(cx - op["center_xy_mm"][0], cy - op["center_xy_mm"][1]) <= op["width_mm"] / 2.0 + w["thickness_mm"]
                        for op in openings_by_wall.get(w["wall_id"], [])
                    )
                    if not in_open_op:
                        rep.err(scope, f"Shot {sid} camera {cam} is inside solid wall {w['wall_id']}")
            for col in geom.get("columns", []):
                if fl in col.get("floors_spanned", [fl]) and cz < parapet_top_z:
                    col_x, col_y = col["center_xy_mm"]
                    cw, ch = col["size_xy_mm"]
                    if abs(cx - col_x) < cw / 2.0 and abs(cy - col_y) < ch / 2.0:
                        rep.err(scope, f"Shot {sid} camera {cam} is inside column {col['column_id']}")
            for a in assets_doc.get("assets", []):
                if a["floor_id"] != fl:
                    continue
                ax0, ay0, az0, ax1, ay1, az1 = a["bbox_mm"]
                if ax0 < cx < ax1 and ay0 < cy < ay1 and az1 >= cz - 800 and az0 <= cz + 150:
                    rep.err(scope, f"Shot {sid} camera {cam} collides with asset {a['asset_id']} bbox={a['bbox_mm']}")

        # Party wall & neighbor screen-left/right check
        if abs(fwd_xy[0]) > 0.35:
            exp_pw_l = "AXIS_B_NORTH" if fwd_xy[0] > 0 else "AXIS_A_SOUTH"
            exp_pw_r = "AXIS_A_SOUTH" if fwd_xy[0] > 0 else "AXIS_B_NORTH"
            if s.get("screen_left_party_wall") not in {exp_pw_l, "NONE"} or s.get("screen_right_party_wall") not in {exp_pw_r, "NONE"}:
                rep.err(scope, f"Shot {sid} screen_left/right_party_wall contradicts camera fwd_x={fwd_xy[0]:.2f}")
            if scope_tag != "INTERIOR":
                exp_nb_l = "GREEN_HOUSE_AXIS_B" if fwd_xy[0] > 0 else "RED_HOUSE_AXIS_A"
                exp_nb_r = "RED_HOUSE_AXIS_A" if fwd_xy[0] > 0 else "GREEN_HOUSE_AXIS_B"
                if s.get("screen_left_neighbor") not in {exp_nb_l, "NONE"} or s.get("screen_right_neighbor") not in {exp_nb_r, "NONE"}:
                    rep.err(scope, f"Shot {sid} screen_left/right_neighbor contradicts camera fwd_x={fwd_xy[0]:.2f}")

        # 9. Near-Plane Clip, 3D Frustum & Deterministic L/C/R Cross-Product Check
        half_h = hfov / 2.0
        half_v = vfov / 2.0
        center_band = 0.22 * half_h
        seen_frame_ids: set[str] = set()

        for zone_name, expected_bucket in (("left_frame", "LEFT"), ("center_frame", "CENTER"), ("right_frame", "RIGHT")):
            for entry in s.get(zone_name, []):
                rid = entry["ref_id"]
                if rid in seen_frame_ids:
                    rep.err(scope, f"Shot {sid} ref_id '{rid}' appears in multiple frame buckets (must be mutually exclusive)")
                seen_frame_ids.add(rid)
                if entry.get("kind") != "ASSET" or rid not in assets_by_id:
                    continue
                asset = assets_by_id[rid]
                bbox = asset["bbox_mm"]
                xmin, ymin, zmin, xmax, ymax, zmax = bbox
                poly2d = [(xmin, ymin), (xmax, ymin), (xmax, ymax), (xmin, ymax)]
                clipped_2d = clip_poly_near_plane_2d(poly2d, (cx, cy), fwd_xy, 100.0)
                clipped_3d = clip_3d_bbox_near_plane(bbox, (cx, cy), fwd_xy, 100.0)
                if not clipped_2d or not clipped_3d:
                    rep.err(scope, f"Shot {sid} {zone_name} asset {rid} lies entirely behind camera near-plane (<100mm)")
                    continue

                bearings = [bearing_deg_2d((cx, cy), fwd_xy, p) for p in clipped_2d]
                min_b, max_b = min(bearings), max(bearings)
                elevs = [math.degrees(math.atan2(p[2] - cz, math.hypot(p[0] - cx, p[1] - cy))) for p in clipped_3d]
                min_e, max_e = min(elevs), max(elevs)

                if max_b < -half_h - 1.5 or min_b > half_h + 1.5:
                    rep.err(scope, f"Shot {sid} asset {rid} bearings [{min_b:.1f}, {max_b:.1f}] outside HFOV ±{half_h:.1f}°")
                if max_e < pitch - half_v - 1.5 or min_e > pitch + half_v + 1.5:
                    rep.err(scope, f"Shot {sid} asset {rid} elev [{min_e:.1f}, {max_e:.1f}] outside VFOV [{pitch - half_v:.1f}, {pitch + half_v:.1f}]")

                acx, acy, _ = asset["anchor_center_mm"]
                dot_ac = (acx - cx) * fwd_xy[0] + (acy - cy) * fwd_xy[1]
                if dot_ac >= 100.0:
                    c_b = bearing_deg_2d((cx, cy), fwd_xy, (acx, acy))
                else:
                    ccx = sum(p[0] for p in clipped_2d) / len(clipped_2d)
                    ccy = sum(p[1] for p in clipped_2d) / len(clipped_2d)
                    c_b = bearing_deg_2d((cx, cy), fwd_xy, (ccx, ccy))

                if abs(c_b) <= center_band or (min_b <= -center_band and max_b >= center_band):
                    calc_bucket = "CENTER"
                elif c_b > 0:
                    calc_bucket = "LEFT"
                else:
                    calc_bucket = "RIGHT"

                if calc_bucket != expected_bucket:
                    rep.err(
                        scope,
                        f"Shot {sid} asset {rid} placed in {zone_name}, but math gives {calc_bucket} (c_b={c_b:.1f}°, range=[{min_b:.1f}, {max_b:.1f}], center_band=±{center_band:.1f}°)",
                    )
                if "center_bearing_deg" in entry and abs(entry["center_bearing_deg"] - c_b) > 2.5:
                    rep.err(scope, f"Shot {sid} asset {rid} center_bearing_deg={entry['center_bearing_deg']} != computed {c_b:.1f}°")

        # 10. 3D Z-Interval Ray-Wall Occlusion & Open-Door Blade Check
        floor_walls = walls_by_floor.get(fl, [])
        floor_blades = door_blades_by_floor.get(fl, [])
        for aid in s.get("visible_asset_ids", []):
            if aid not in assets_by_id:
                rep.err(scope, f"Shot {sid} visible_asset_ids references unknown '{aid}'")
                continue
            asset = assets_by_id[aid]
            # Verbatim frozen_visual_descriptor check (Rule 11)
            desc = asset.get("frozen_visual_descriptor", "")
            if desc and norm_ws(desc) not in norm_ws(s.get("prompt_en", "")):
                rep.err(scope, f"Shot {sid} prompt_en missing verbatim frozen_visual_descriptor for {aid}")

            xmin, ymin, zmin, xmax, ymax, zmax = asset["bbox_mm"]
            acx, acy, acz = asset["anchor_center_mm"]
            dx_in = min(20.0, (xmax - xmin) * 0.15)
            dy_in = min(20.0, (ymax - ymin) * 0.15)
            dz_in = min(20.0, (zmax - zmin) * 0.15)
            sample_pts = [
                (acx, acy, acz),
                (xmin + dx_in, ymin + dy_in, zmax - dz_in),
                (xmax - dx_in, ymin + dy_in, zmax - dz_in),
                (xmin + dx_in, ymax - dy_in, zmax - dz_in),
                (xmax - dx_in, ymax - dy_in, zmax - dz_in),
                (acx, acy, zmin + dz_in),
            ]
            if asset["floor_id"] == fl:
                any_clear = False
                for pt in sample_pts:
                    blocked = False
                    # Test against walls on fl
                    for w in floor_walls:
                        wpoly = w["polygon_xy_mm"]
                        is_host = w["wall_id"] == asset.get("host_wall_id")
                        for q1, q2 in poly_edges(wpoly):
                            hit = seg_intersect_2d((cx, cy), (pt[0], pt[1]), q1, q2)
                            if hit is None:
                                continue
                            t_ray, _, hx, hy = hit
                            z_hit = cz + t_ray * (pt[2] - cz)
                            if w["z_min_mm"] <= z_hit <= w["z_max_mm"]:
                                if is_host and point_in_poly(pt[0], pt[1], wpoly, tol=10.0) and math.hypot(hx - pt[0], hy - pt[1]) <= min(25.0, w["thickness_mm"] * 0.45):
                                    continue
                                # Check if passing through an OPEN/transparent opening on this wall
                                through_open = False
                                for op in openings_by_wall.get(w["wall_id"], []):
                                    if op["sill_z_mm"] <= z_hit <= op["lintel_z_mm"] and (
                                        op["render_state"] in OPEN_RENDER_STATES
                                        or op.get("is_transparent_when_closed")
                                        or op["kind"] in TRANSPARENT_OPENING_KINDS
                                    ):
                                        ox, oy = op["center_xy_mm"]
                                        if math.hypot(hx - ox, hy - oy) <= op["width_mm"] / 2.0 + w["thickness_mm"]:
                                            through_open = True
                                            break
                                if not through_open:
                                    blocked = True
                                    break
                        if blocked:
                            break
                    # Test against OPEN_90 opaque door blades
                    if not blocked:
                        for blade in floor_blades:
                            hit = seg_intersect_2d((cx, cy), (pt[0], pt[1]), blade["p1"], blade["p2"])
                            if hit is not None:
                                t_ray = hit[0]
                                z_hit = cz + t_ray * (pt[2] - cz)
                                if blade["z_min_mm"] <= z_hit <= blade["z_max_mm"]:
                                    blocked = True
                                    break
                    if not blocked:
                        any_clear = True
                        break
                if not any_clear:
                    rep.err(scope, f"Shot {sid} asset {aid} is 100% occluded by opaque walls/open-door blades from camera {cam}")
            else:
                # Cross-floor visibility check: ray must traverse a vertical_void opening or non-indoor space
                slab_planes = []
                floors_pair = {fl, asset["floor_id"]}
                if "tret" in floors_pair and ("lau_1" in floors_pair or "tang_mai" in floors_pair):
                    slab_planes.append(("lau_1", geom.get("levels", {}).get("lau_1_interior", {}).get("local_floor_z_mm", 4200)))
                if "tang_mai" in floors_pair and ("lau_1" in floors_pair or "tret" in floors_pair):
                    slab_planes.append(("tang_mai", geom.get("levels", {}).get("tang_mai", {}).get("local_floor_z_mm", 7800)))
                for slab_floor, slab_z in slab_planes:
                    if abs(acz - cz) > 100:
                        t_slab = (slab_z - cz) / (acz - cz)
                        if 0.0 < t_slab < 1.0:
                            sx = cx + t_slab * (acx - cx)
                            sy = cy + t_slab * (acy - cy)
                            in_void = any(
                                point_in_poly(sx, sy, v.get("slab_opening_polygon_xy_mm", v.get("polygon_xy_mm", [])), tol=25.0)
                                for v in voids_by_id.values()
                            )
                            in_stair = any(
                                point_in_poly(sx, sy, st.get("footprint_polygon_xy_mm", []), tol=25.0)
                                for st in stairs_by_id.values()
                            )
                            in_indoor_room = any(
                                not r.get("is_outdoor", False) and point_in_poly(sx, sy, r["polygon_xy_mm"], tol=0.0)
                                for r in rooms_by_id.values()
                                if r["floor_id"] == slab_floor
                            )
                            if in_indoor_room and not (in_void or in_stair):
                                rep.err(scope, f"Shot {sid} cross-floor asset {aid} ray pierces solid {slab_floor} slab at ({sx:.0f}, {sy:.0f}, {slab_z}) outside any thong_tang/stair void")

        # 11. Site Photo Directives & Camera Map Pixel Bounds
        if scope_tag in EXTERIOR_SHOT_SCOPES:
            srefs = s.get("reference_inputs", {}).get("site_photo_refs", [])
            if not srefs:
                rep.err(scope, f"Shot {sid} ({scope_tag}) missing reference_inputs.site_photo_refs")
            directives = set(s.get("site_photo_edit_directives", []))
            if "BACKFILL_TO_RED_HOUSE_GRADE" not in directives:
                rep.err(scope, f"Shot {sid} ({scope_tag}) missing BACKFILL_TO_RED_HOUSE_GRADE in site_photo_edit_directives")

        # Check camera_map_*.png dimensions & calibration target bounds
        plan_key = f"{scope}/{fl}"
        map_path = option_dir / f"references/camera_map_{fl}.png"
        plan_path = option_dir / f"references/plan_{fl}.png"
        try:
            mw, mh = png_dimensions(map_path)
            pw, ph = png_dimensions(plan_path)
            if (mw, mh) != (pw, ph):
                rep.err(scope, f"{map_path.name} size ({mw}x{mh}) != {plan_path.name} ({pw}x{ph})")
            if calibration and plan_key in calibration.get("plans", {}):
                cal = calibration["plans"][plan_key]
                u0 = cal["origin_px"]["u0_x_mm_0"]
                v0 = cal["origin_px"]["v0_y_mm_0_axis_A"]
                sx = cal["mm_per_px_x"]
                sy = cal["mm_per_px_y"]
                tu = u0 + tx / sx
                tv = v0 - ty / sy
                if not (0 <= tu < mw and 0 <= tv < mh):
                    rep.err(scope, f"Shot {sid} target_pos_mm projects outside {map_path.name} bounds: ({tu:.1f}, {tv:.1f})")
                if cam_room_id not in {"EXTERIOR_STREET", "EXTERIOR_AERIAL"}:
                    cu = u0 + cx / sx
                    cv = v0 - cy / sy
                    if not (0 <= cu < mw and 0 <= cv < mh):
                        rep.err(scope, f"Shot {sid} on-lot camera_pos_mm projects outside {map_path.name} bounds: ({cu:.1f}, {cv:.1f})")
        except Exception as exc:
            rep.err(scope, f"PNG dimension/calibration check failed for {fl}: {exc}")

    return canon_sha, site_ctx


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate 80 NCT PA1 & PA2 architectural core datasets.")
    parser.add_argument("--root", type=Path, default=Path("/home/chot-nhanh/Downloads/demo"), help="Repository root directory")
    parser.add_argument("--option", choices=["phuong-an-1", "phuong-an-2", "PA1", "PA2"], default=None, help="Validate a single option independently")
    parser.add_argument("--calibration-json", type=Path, default=DEFAULT_CALIBRATION_PATH, help="Path to plan_pixel_calibration.json")
    parser.add_argument("--shared-canon-json", type=Path, default=DEFAULT_SHARED_CANON_PATH, help="Path to locked shared_visual_canon.json")
    args = parser.parse_args()

    calibration = None
    if args.calibration_json.is_file():
        calibration = json.loads(args.calibration_json.read_text(encoding="utf-8"))

    shared_canon_sha = sha256_file(args.shared_canon_json) if args.shared_canon_json.is_file() else None
    rep = ValidationReport()

    if args.option:
        opt_name = "phuong-an-1" if args.option in {"phuong-an-1", "PA1"} else "phuong-an-2"
        validate_option(args.root / opt_name, calibration, shared_canon_sha, rep)
    else:
        for root_doc in ("DATA_ARCHITECTURE_ADR.md", "SO_SANH_2_PHUONG_AN.md", "README.md"):
            if not (args.root / root_doc).is_file():
                rep.err("root", f"Missing required root document: {root_doc}")

        sha1, ctx1 = validate_option(args.root / "phuong-an-1", calibration, shared_canon_sha, rep)
        sha2, ctx2 = validate_option(args.root / "phuong-an-2", calibration, shared_canon_sha, rep)

        if sha1 and sha2 and sha1 != sha2:
            rep.err("cross-option", f"03_visual_canon_materials.json SHA-256 mismatch: PA1={sha1[:12]} vs PA2={sha2[:12]}")
        if ctx1 and ctx2:
            for key in ("site_gps", "true_compass_mapping", "earthwork_and_grade_lock", "surrounding_context_by_cad_axis"):
                if ctx1.get(key) != ctx2.get(key):
                    rep.err("cross-option", f"07_site_context_real_world.json mismatch on shared key '{key}' between PA1 and PA2")

    for w in rep.warnings:
        print(w)
    for e in rep.errors:
        print(e)

    if rep.errors:
        print(f"\nFAILED: {len(rep.errors)} error(s), {len(rep.warnings)} warning(s).")
        return 1
    print(f"PASSED: 0 errors, {len(rep.warnings)} warning(s).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
