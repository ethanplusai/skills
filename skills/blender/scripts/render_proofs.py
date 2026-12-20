"""Render matching PNG anchors and proofs.json from the active scene of a saved blend."""

import argparse
import json
from pathlib import Path
import struct
import sys

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view


def configure(scene, args):
    render = scene.render
    if render.use_multiview:
        raise ValueError("Use a single-view scene for camera proofs")
    if args.track and args.track not in scene.objects:
        raise ValueError(f"No object named {args.track!r} in scene {scene.name!r}")
    if args.percent is not None:
        if not 1 <= args.percent <= 100:
            raise ValueError("--percent must be between 1 and 100")
        render.resolution_percentage = args.percent
    settings, key = None, None
    if render.engine == "CYCLES":
        settings, key = scene.cycles, "samples"
    elif render.engine in {"BLENDER_EEVEE", "BLENDER_EEVEE_NEXT"}:
        settings, key = scene.eevee, "taa_render_samples"
    if args.samples is not None:
        if settings is None:
            raise ValueError(f"--samples is unsupported for {render.engine}")
        limit = settings.bl_rna.properties[key].hard_max
        if not 1 <= args.samples <= limit:
            raise ValueError(f"--samples must be between 1 and {limit}")
        setattr(settings, key, args.samples)

    # Keep the compositor, but prevent extra writes to the artist's output paths.
    trees = list(bpy.data.node_groups) + [getattr(s, "node_tree", None) for s in bpy.data.scenes]
    for tree in trees:
        if tree and tree.type == "COMPOSITING":
            for node in tree.nodes:
                if node.type == "OUTPUT_FILE":
                    node.mute = True
    if hasattr(render.image_settings, "media_type"):
        render.image_settings.media_type = "IMAGE"
    render.image_settings.file_format = "PNG"
    return getattr(settings, key) if settings is not None else None


def projected_size(scene, graph, camera, obj):
    """Unoccluded evaluated mesh extents before render borders and compositing."""
    vertices = obj.data.vertices
    if not vertices:
        return None
    r = scene.render
    projection = camera.calc_matrix_camera(
        graph, x=r.resolution_x, y=r.resolution_y,
        scale_x=r.pixel_aspect_x, scale_y=r.pixel_aspect_y)
    view = camera.matrix_world.normalized().inverted() @ obj.matrix_world
    coords = np.empty((len(vertices), 3), dtype=np.float32)
    vertices.foreach_get("co", coords.ravel())
    matrix = np.asarray(projection @ view)
    clip = coords @ matrix[:, :3].T + matrix[:, 3]
    # A mesh crossing the near plane has no useful uncut silhouette in this view.
    if np.any(clip[:, 3] <= 0) or np.any(clip[:, 2] < -clip[:, 3]):
        return None
    points = clip[:, :2] / clip[:, 3:] * (0.5, -0.5) + 0.5
    left, top = points.min(axis=0)
    right, bottom = points.max(axis=0)
    return dict(left=float(left), top=float(top), width=float(right - left),
                height=float(bottom - top))


def anchor(scene, frame, track):
    scene.frame_set(frame)
    if scene.frame_current != frame:
        raise ValueError(f"Frame {frame} is outside Blender's supported range")
    if not scene.camera or scene.camera.type != "CAMERA":
        raise ValueError(f"No active camera at frame {frame}")
    graph = bpy.context.evaluated_depsgraph_get()
    camera = scene.camera.evaluated_get(graph)
    item = dict(frame=frame, camera=camera.name, camera_type=camera.data.type,
                matrix_world=[list(row) for row in camera.matrix_world], lens_mm=camera.data.lens)
    if track:
        if camera.data.type not in {"PERSP", "ORTHO"}:
            raise ValueError("--track requires a perspective or orthographic camera")
        obj = scene.objects[track].evaluated_get(graph)
        origin = obj.matrix_world.translation
        x, y, depth = world_to_camera_view(scene, camera, origin)
        # Coordinates refer to the uncropped camera gate, before compositor effects.
        item["track"] = dict(object=track, x=x, y=1 - y, depth=depth)
        if obj.type == "MESH":
            item["track"]["mesh_box"] = projected_size(scene, graph, camera, obj)
    return item


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="new proof directory")
    parser.add_argument("--frames", type=int, nargs="+", required=True, help="absolute frame numbers")
    parser.add_argument("--percent", type=int, help="override resolution percentage")
    parser.add_argument("--samples", type=int, help="override Cycles or EEVEE render samples")
    parser.add_argument("--track", help="project origin and mesh extents in the full camera frame")
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else [])
    if not bpy.data.filepath:
        parser.error("load a saved .blend before running this script")
    if len(set(args.frames)) != len(args.frames):
        parser.error("duplicate frames would overwrite a proof")
    scene = bpy.context.scene
    out = args.out.expanduser().absolute()
    try:
        samples = configure(scene, args)
        out.mkdir(parents=True, exist_ok=False)
        records = []
        for frame in args.frames:
            item = anchor(scene, frame, args.track)
            sign = "-" if frame < 0 else ""
            path = out / f"frame_{sign}{abs(frame):04d}.png"
            scene.render.filepath = str(path)
            if "FINISHED" not in bpy.ops.render.render(write_still=True):
                raise RuntimeError(f"Render cancelled at frame {frame}")
            with path.open("rb") as image:
                header = image.read(24)
            if len(header) != 24 or header[:8] != b"\x89PNG\r\n\x1a\n":
                raise ValueError(f"Invalid PNG at {path}")
            item["file"] = path.name
            item["width"], item["height"] = struct.unpack(">II", header[16:])
            records.append(item)
        report = dict(blend=bpy.data.filepath, scene=scene.name, engine=scene.render.engine,
                      percent=scene.render.resolution_percentage, samples=samples, frames=records)
        with (out / "proofs.json").open("x", encoding="utf-8") as file:
            json.dump(report, file, indent=2, allow_nan=False)
            file.write("\n")
    except (OSError, RuntimeError, ValueError, OverflowError) as exc:
        parser.error(str(exc))
    print(out / "proofs.json")


if __name__ == "__main__":
    main()
