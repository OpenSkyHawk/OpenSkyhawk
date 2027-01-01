"""List every clickable cockpit control with its movement, size and shape group.

Reads the A-4E-C cockpit model (EDM version 10) and clickabledata.lua. Read only.
Needs numpy. Sizes are real-world mm, at the 1.107 viewer scale.

    python edm_controls.py "<...>/Mods/aircraft/A-4E-C/Cockpit" > controls_raw.csv

Columns: native_id, name, motion (arg:kind:travel, one per movement), min_width_mm and
max_width_mm (across the axis), height_mm (along it), x/y/z_mm (pivot), shape_group (same
number = same shape and size). For toggles the axis is the hinge, so use bat_mm and tip_mm.
"""
import collections
import csv
import re
import struct
import sys
from pathlib import Path

import numpy as np

SCALE = 1107.0  # model units (m) to real-world mm
TOGGLE_TRAVEL = (25, 30, 43, 45)  # degrees


class Edm:
    def __init__(self, path):
        self.b = Path(path).read_bytes()
        if self.b[:3] != b"EDM" or struct.unpack_from("<H", self.b, 3)[0] != 10:
            raise SystemExit("not an EDM version 10 file")
        n = struct.unpack_from("<I", self.b, 5)[0]
        self.strings = [s.decode("latin1") for s in self.b[9 : 9 + n].split(b"\0")]
        self.o = 9 + n
        self.read_nodes()
        self.read_meshes()

    def u(self, fmt):
        v = struct.unpack_from("<" + fmt, self.b, self.o)
        self.o += struct.calcsize("<" + fmt)
        return v if len(v) > 1 else v[0]

    def name(self):
        n = self.u("I")
        self.o += n
        return self.b[self.o - n : self.o].decode("latin1")

    def base(self):
        self.name()
        self.u("I")
        for _ in range(self.u("I")):
            kind = self.strings[self.u("I")]
            self.u("I")
            self.u({"<float>": "f", "d int>": "I", "Vec2f>": "2f", "Vec3f>": "3f"}[kind[-7:] if kind.endswith("<float>") else kind[-6:]])

    def read_nodes(self):
        # The node list starts at the plain root node, preceded by the node count.
        tag = struct.pack("<I", self.strings.index("model::Node"))
        i = self.o
        while True:
            i = self.b.index(tag, i + 1)
            count, length = struct.unpack_from("<I", self.b, i - 4)[0], struct.unpack_from("<I", self.b, i + 4)[0]
            if 100 < count < 20000 and length < 100:
                break
        self.o = i
        self.nodes = []
        for _ in range(count):
            kind = self.strings[self.u("I")].split("::")[1]
            self.base()
            d = {"move": []}
            if kind == "TransformNode":
                d["m"] = self.u("16d")
            elif kind == "ArgVisibilityNode":
                for _ in range(self.u("I")):
                    self.u("I")
                    for _ in range(self.u("I")):
                        self.u("2d")
            elif kind.startswith("Arg"):
                d["m"], d["pos"], d["q"], _, d["s"] = (self.u(f) for f in ("16d", "3d", "4d", "4d", "3d"))
                for what, fmt in (("slide", "4d"), ("rot", "5d")):
                    for _ in range(self.u("I")):
                        arg = self.u("I")
                        d["move"].append((what, arg, [self.u(fmt) for _ in range(self.u("I"))]))
                for _ in range(self.u("I")):
                    self.u("I")
                    for fmt in ("5d", "4d"):
                        for _ in range(self.u("I")):
                            self.u(fmt)
            elif kind != "Node":
                raise SystemExit("unknown node type " + kind)
            self.nodes.append(d)
        self.parent = self.u(f"{count}i")
        self.world = []
        self.kids = collections.defaultdict(list)
        for i, d in enumerate(self.nodes):
            p = self.parent[i]
            self.world.append(local(d) if p < 0 else self.world[p] @ local(d))
            self.kids[p].append(i)

    def read_meshes(self):
        group = struct.pack("<I", self.strings.index("RENDER_NODES"))
        kind = self.strings.index("model::RenderNode")
        i = self.b.index(group, self.o)
        while struct.unpack_from("<I", self.b, i + 8)[0] != kind:
            i = self.b.index(group, i + 1)
        self.o = i + 4
        self.mesh = collections.defaultdict(list)
        for _ in range(self.u("I")):
            if self.u("I") != kind:
                raise SystemExit("lost place in the mesh list")
            self.base()
            self.u("2I")
            n = self.u("I")
            owners = [self.u("Iii" if n > 1 else "Ii")[0] for _ in range(n)]
            nv, stride = self.u("2I")
            v = np.frombuffer(self.b, "<f4", nv * stride, self.o).reshape(nv, stride)
            self.o += nv * stride * 4
            size = {0: "u1", 1: "<u2", 2: "<u4"}[self.u("B")]
            ni, _ = self.u("2I")
            tri = np.frombuffer(self.b, size, ni, self.o).astype(int).reshape(-1, 3)
            self.o += ni * np.dtype(size).itemsize
            own = v[:, 3].astype(int)[tri[:, 0]] if n > 1 else np.zeros(len(tri), int)
            for k in np.unique(own):
                self.mesh[owners[k]].append(v[:, :3][tri[own == k]].astype(float))
        if self.o != len(self.b):
            raise SystemExit("file not read to the end: format differs from what this script expects")

    def triangles(self, i):
        out = [t @ self.world[i][:3, :3].T + self.world[i][:3, 3] for t in self.mesh.get(i, [])]
        for k in self.kids[i]:
            out += self.triangles(k)
        return out


def quat(q):
    x, y, z, w = q
    return np.array([
        [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
        [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
        [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
    ])


def mat(r=np.eye(3), t=(0, 0, 0)):
    m = np.eye(4)
    m[:3, :3], m[:3, 3] = r, t
    return m


def local(d):
    """Node transform with every argument at the key nearest 0."""
    if "m" not in d:
        return np.eye(4)
    m = np.array(d["m"]).reshape(4, 4).T
    if "q" not in d:
        return m
    at0 = {w: [min(k, key=lambda x: abs(x[0]))[1:] for w2, _, k in d["move"] if w2 == w and k] for w in ("slide", "rot")}
    m = m @ mat(t=d["pos"])
    for p in at0["slide"]:
        m = m @ mat(t=p)
    m = m @ mat(quat(d["q"]))
    for q in at0["rot"]:
        m = m @ mat(quat(q))
    return m @ mat(np.diag(d["s"]))


def movement(edm, i, what, keys):
    """Travel (degrees or mm) and world axis of one movement of node i."""
    d, p = edm.nodes[i], edm.parent[i]
    frame = (edm.world[p] if p >= 0 else np.eye(4))[:3, :3] @ np.array(d["m"]).reshape(4, 4).T[:3, :3]
    v = np.array([k[1:] for k in keys])
    if what == "slide":
        step = (v - v[0])[np.linalg.norm(v - v[0], axis=1).argmax()]
        travel, axis = np.linalg.norm(frame @ step) * SCALE, frame @ step
    else:
        dots = np.clip(np.abs((v[:-1] * v[1:]).sum(1)), 0, 1)
        travel = np.degrees(2 * np.arccos(dots)).sum()
        mid = min(v[1:], key=lambda q: abs(abs(q @ v[0]) - 0.5))
        r = quat(mid) @ quat(v[0]).T
        axis = frame @ quat(d["q"]) @ np.array([r[2, 1] - r[1, 2], r[0, 2] - r[2, 0], r[1, 0] - r[0, 1]])
    n = np.linalg.norm(axis)
    return (travel, axis / n) if n > 1e-12 else None


def spread(pts, a):
    """Smallest and largest width across axis a, and the height along it."""
    h = np.eye(3)[np.abs(a).argmin()]
    s = np.cross(h, a)
    s /= np.linalg.norm(s)
    t = np.linspace(0, np.pi, 60, endpoint=False)
    w = np.ptp(pts @ (np.outer(np.cos(t), s) + np.outer(np.sin(t), np.cross(a, s))).T, axis=0)
    return w.min(), w.max(), np.ptp(pts @ a)


def main(cockpit):
    edm = Edm(cockpit + "/Shapes/Cockpit_A-4E.edm")
    moves = collections.defaultdict(list)
    for i, d in enumerate(edm.nodes):
        for what, arg, keys in d["move"]:
            if len(keys) > 1:
                moves[arg].append((i, what, keys))
    lua = Path(cockpit, "Scripts/clickabledata.lua").read_text(encoding="latin1")
    out = csv.writer(sys.stdout, lineterminator="\n")
    out.writerow("native_id name motion min_width_mm max_width_mm height_mm bat_mm tip_mm x_mm y_mm z_mm shape_group".split())
    groups = []
    for point, title, rest in re.findall(r'^elements\["PNT_(\w+)"\]\s*=\s*\w+\(\s*"([^"]+)"(.*)$', lua, re.M):
        # Whole numbers in the call include the animation arguments. Small ones are position counts.
        nums = [int(x) for x in re.findall(r"(?<![\w.])(\d{2,4})(?![\w.])", rest.split("--")[0]) if int(x) > 20]
        args = dict.fromkeys(([int(point)] if point.isdigit() else []) + nums)
        found = [(a, i, w, movement(edm, i, w, k)) for a in args for i, w, k in moves.get(a, [])]
        found = [f for f in found if f[3]]
        if not found:
            print("no moving part:", point, title, file=sys.stderr)
            continue
        _, node, what, (travel, axis) = found[0]
        tris = edm.triangles(node)
        motion = "; ".join(f"{a}:{w}:{t:.1f}" if w == "slide" else f"{a}:{w}:{t:.0f}" for a, _, w, (t, _) in found)
        pivot = edm.world[node][:3, 3] * SCALE
        row = [point, title, motion]
        if tris:
            tri = np.concatenate(tris) * SCALE
            pts = tri.reshape(-1, 3)
            row += [f"{v:.1f}" for v in spread(pts, axis)]
            bat = ["", ""]
            if what == "rot" and round(travel) in TOGGLE_TRAVEL and len(tri) < 700:
                c = (pts - pivot).mean(0)
                c -= (c @ axis) * axis
                along = (pts - pivot) @ (c / np.linalg.norm(c))
                bat = [f"{np.ptp(along):.1f}", f"{np.ptp(pts[along > along.max() - 8] @ axis):.1f}"]
            row += bat
            area = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1) / 2
            r = np.linalg.norm(pts - (tri.mean(1) * area[:, None]).sum(0) / area.sum(), axis=1)
            sig = np.r_[np.quantile(r, [0.1, 0.5, 0.9, 1]), np.sqrt(area.sum())]
            for g, (n, ref) in enumerate(groups):
                if abs(n - len(tri)) <= 0.02 * n and np.all(np.abs(sig - ref) <= 0.03 * ref + 0.05):
                    break
            else:
                g = len(groups)
                groups.append((len(tri), sig))
        else:
            row += [""] * 5
            g = ""
        out.writerow(row + [f"{v:.0f}" for v in pivot] + [g])


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    main(sys.argv[1])
