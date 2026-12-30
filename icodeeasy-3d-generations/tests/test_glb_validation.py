"""Offline checks for GLB containers and glTF resource declarations."""

import base64
import io
import json
import struct
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from test_model3d_task import PNG, TRIANGLE, TRIANGLE_URI, cli, invoke, make_glb, triangle_manifest


def manifest(**fields):
    # Keep each tested declaration independent from the actual mesh.
    doc = triangle_manifest(TRIANGLE_URI)
    if "buffers" in fields:
        doc["bufferViews"][0]["buffer"] = len(fields["buffers"])
        fields["buffers"] = fields["buffers"] + doc["buffers"]
    return json.dumps({**doc, **fields}).encode()


def glb_with_chunks(document, *chunks):
    body = make_glb(document)
    for kind, data in chunks:
        body += len(data).to_bytes(4, "little") + kind + data
    return body[:8] + len(body).to_bytes(4, "little") + body[12:]


class GLBValidationTests(unittest.TestCase):
    def test_bin_backing_and_alignment(self):
        embedded = {"uri": "data:;base64,AA%3D%3D", "byteLength": 1}
        for buffers, size, valid in [
            ([{"byteLength": 9}], 0, False), ([{"byteLength": 9}], 8, False),
            ([{"byteLength": 9}], 12, True), ([{"byteLength": 12}], 12, True),
            ([{"byteLength": 8}], 12, False), ([{}], 4, False),
            ([{"byteLength": 4}] * 2, 4, False), ([embedded, {"byteLength": 4}], 4, False),
            ([embedded], 4, False),
            ([{"byteLength": 4}, embedded], 4, True), ([embedded], 0, True),
        ]:
            chunks = [(b"BIN\0", bytes(size))] if size else []
            data = glb_with_chunks(manifest(buffers=buffers), *chunks)
            with self.subTest(buffers=buffers, size=size):
                self.assertEqual(cli.valid_glb(io.BytesIO(data), len(data)), valid)

    def test_chunk_order_and_sizes(self):
        doc = manifest(buffers=[{"byteLength": 4}])
        binary, extra = (b"BIN\0", b"mesh"), (b"EXT0", b"more")
        for chunks, valid in [
            ([binary, extra], True), ([extra, binary], False), ([binary, binary], False),
            ([binary, (b"JSON", b"{}  ")], False), ([(b"BIN\0", b"abc")], False),
            ([binary, (b"EXT0", b"")], False),
        ]:
            data = glb_with_chunks(doc, *chunks)
            with self.subTest(chunks=chunks):
                self.assertEqual(cli.valid_glb(io.BytesIO(data), len(data)), valid)
        data = glb_with_chunks(doc, binary)
        self.assertFalse(cli.valid_glb(io.BytesIO(data[:-1]), len(data)))

    def test_data_uri_validation_in_both_formats(self):
        for uri, size, valid in [
            ("", 1, False), ("data:", 1, False), ("data:,", 1, False),
            ("data:,%xx", 1, False), ("data:,a%", 1, False), ("data:,%FF+", 2, True),
            ("data:;base64,", 1, False), ("data:;base64,AAAA!***", 1, False),
            ("data:;base64,AA", 1, False), ("data:;base64,AA==", 2, False),
            ("DATA:application/octet-stream;BASE64,AA%3d%3d", 1, True),
        ]:
            for embedded in (False, True):
                with self.subTest(uri=uri, embedded=embedded):
                    doc = manifest(buffers=[{"uri": uri, "byteLength": size}])
                    self.assertEqual(cli.valid_manifest(doc, embedded=embedded), valid)
                    if size == 1:
                        # A one-byte data URI may hold data, but never a valid texture.
                        doc = manifest(images=[{"uri": uri}])
                        self.assertFalse(cli.valid_manifest(doc, embedded=embedded))

    def test_external_resources_preserve_uri_and_largest_minimum(self):
        raw = "./mesh%2EBIN"
        doc = manifest(buffers=[{"uri": raw, "byteLength": size} for size in (9, 5)],
                       images=[{"uri": "paint.JPG"}, {"uri": "data:image/png;base64," + base64.b64encode(PNG).decode()}])
        refs = {}
        self.assertTrue(cli.valid_manifest(doc, embedded=False, references=refs))
        self.assertEqual(refs, {raw: 9, "paint.JPG": 1})
        self.assertFalse(cli.valid_manifest(doc, embedded=True))

    def test_embedded_image_and_material_references(self):
        doc = triangle_manifest()
        doc["bufferViews"].append({"buffer": 0, "byteLength": len(PNG), "byteOffset": len(TRIANGLE)})
        doc["buffers"][0]["byteLength"] += len(PNG)
        doc["images"] = [{"bufferView": 1, "mimeType": "image/png"}]
        doc["textures"] = [{"source": 0}]
        doc["materials"] = [{"pbrMetallicRoughness": {"baseColorTexture": {"index": 0}}}]
        doc["meshes"][0]["primitives"][0]["material"] = 0
        data = TRIANGLE + PNG
        data += bytes(-len(data) % 4)
        for mime, source, expected in (("image/png", 0, True), ("image/jpeg", 0, False), ("image/png", 1, False)):
            doc["images"][0]["mimeType"] = mime
            doc["textures"][0]["source"] = source
            glb = glb_with_chunks(json.dumps(doc).encode(), (b"BIN\0", data))
            self.assertEqual(cli.valid_glb(io.BytesIO(glb), len(glb)), expected)

    def test_draco_only_requires_an_uncompressed_fallback(self):
        doc = triangle_manifest()
        extension = "KHR_draco_mesh_compression"
        doc["extensionsUsed"] = [extension]
        primitive = doc["meshes"][0]["primitives"][0]
        primitive["extensions"] = {extension: {"bufferView": 1, "attributes": {"POSITION": 0}}}
        doc["buffers"][0]["byteLength"] += 4
        doc["bufferViews"].append({"buffer": 0, "byteLength": 4, "byteOffset": len(TRIANGLE)})
        with tempfile.TemporaryDirectory() as directory, patch.object(cli, "request_json", side_effect=AssertionError):
            path = Path(directory) / "model.glb"
            for expected in (0, 1):
                if expected:
                    del doc["accessors"][0]["bufferView"]
                    doc["extensionsRequired"] = [extension]
                path.write_bytes(glb_with_chunks(json.dumps(doc).encode(), (b"BIN\0", TRIANGLE + b"test")))
                self.assertEqual(invoke(["upload", str(path), "--dry-run"])[0], expected)
            self.assertEqual(invoke(["upload", str(path), "--confirm-upload"])[0], 1)

    def test_invalid_declarations_are_rejected(self):
        for doc in [
            manifest(buffers=[{"uri": "data:,x", "byteLength": value}])
            for value in (True, False, 1.0, 0, -1, None, "1")
        ] + [
            manifest(buffers=[{"byteLength": 1}]), manifest(buffers=[{"uri": 7, "byteLength": 1}]),
            manifest(buffers=[{"uri": "x.png", "byteLength": 1}]), manifest(images=[{"uri": "x.bin"}]),
            manifest(images=[{"bufferView": -1}]), manifest(images=[{"bufferView": True}]),
            manifest(images=[{"bufferView": 0}]), manifest(images=[{"bufferView": 0, "uri": "data:,x"}]),
            manifest(images=[{"bufferView": 1, "mimeType": "image/png"}]),
            manifest(images=[{}]), manifest(images=[{"uri": None}]), manifest(images=[None]),
            manifest(extras=float("nan")),
        ]:
            with self.subTest(doc=doc):
                self.assertFalse(cli.valid_manifest(doc, embedded=False))
                self.assertFalse(cli.valid_manifest(doc, embedded=True))

    def test_broken_geometry_fails_glb_and_gltf(self):
        for field, changes in [
            ("bufferViews", {"byteLength": 48}), ("bufferViews", {"byteOffset": 2**63 - 1}),
            ("bufferViews", {"buffer": 1}), ("bufferViews", {"buffer": False}),
            ("bufferViews", {"byteStride": 8}), ("bufferViews", {"byteStride": 16}),
            ("accessors", {"bufferView": -1}), ("accessors", {"bufferView": 1}),
            ("accessors", {"count": 6}), ("accessors", {"count": 2**62 + 2}),
            ("accessors", {"byteOffset": 4}), ("accessors", {"componentType": 5124}),
            ("accessors", {"type": "VEC2"}), ("accessors", {"normalized": True}),
            ("nodes", {"mesh": 1}), ("nodes", {"children": [0]}), ("scenes", {"nodes": []}),
            ("meshes", {"primitives": []}), ("meshes", {"primitives": [{"attributes": {"NORMAL": 0}}]}),
            ("meshes", {"primitives": [{"attributes": {"POSITION": 1}}]}),
            ("meshes", {"primitives": [{"attributes": {"POSITION": 0}, "indices": 0}]}),
            ("meshes", {"primitives": [{"attributes": {"POSITION": 0}, "mode": 1}]}),
        ]:
            doc = triangle_manifest(TRIANGLE_URI)
            doc[field][0].update(changes)
            data = json.dumps(doc).encode()
            with self.subTest(field=field, changes=changes):
                self.assertFalse(cli.valid_manifest(data, embedded=False))
                glb = make_glb(data)
                self.assertFalse(cli.valid_glb(io.BytesIO(glb), len(glb)))
        for data in (b'{"asset":{"version":"2.0"}}', manifest(scene=1), manifest(nodes=[{}]),
                     manifest(asset={"version": "2.0", "minVersion": "2.1"})):
            self.assertFalse(cli.valid_manifest(data, embedded=True))

    def test_accessors_respect_matrix_alignment_and_sparse_values(self):
        doc = triangle_manifest(TRIANGLE_URI)
        doc["extensionsUsed"] = ["KHR_materials_unlit"]
        doc["accessors"].append({"bufferView": 1, "componentType": 5121, "count": 2, "type": "MAT3"})
        doc["bufferViews"].append({"buffer": 0, "byteLength": 23})
        self.assertTrue(cli.valid_manifest(json.dumps(doc).encode(), embedded=True))
        doc["bufferViews"][1]["byteLength"] = 22
        self.assertFalse(cli.valid_manifest(json.dumps(doc).encode(), embedded=True))
        doc["accessors"].pop()
        doc["accessors"][0].pop("bufferView")
        doc["accessors"][0]["sparse"] = {
            "count": 3, "indices": {"bufferView": 1, "componentType": 5121}, "values": {"bufferView": 0}}
        doc["bufferViews"][1] = {"buffer": 1, "byteLength": 3}
        doc["buffers"].append({"uri": "data:,%00%01%02", "byteLength": 3})
        self.assertTrue(cli.valid_manifest(json.dumps(doc).encode(), embedded=True))
        doc["accessors"][0]["sparse"]["values"]["byteOffset"] = 4
        self.assertFalse(cli.valid_manifest(json.dumps(doc).encode(), embedded=True))

    def test_interleaved_coordinates_and_indices_in_all_sources(self):
        doc = triangle_manifest()
        doc["meshes"][0]["primitives"][0]["indices"] = 1
        doc["accessors"].append({"bufferView": 1, "componentType": 5123, "count": 3, "type": "SCALAR"})
        doc["bufferViews"] = [{"buffer": 0, "byteLength": 44, "byteStride": 16},
                              {"buffer": 0, "byteOffset": 44, "byteLength": 6}]
        doc["buffers"][0]["byteLength"] = 50
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "mesh.bin"
            for index, y, expected in [(2, 1.0, True), (3, 1.0, False), (2, float("nan"), False)]:
                data = TRIANGLE[:12] + bytes(4) + TRIANGLE[12:24] + bytes(4) + struct.pack("<fff3H", 0, y, 0, 0, 1, index)
                doc["buffers"][0].pop("uri", None)
                glb = glb_with_chunks(json.dumps(doc).encode(), (b"BIN\0", data + bytes(2)))
                with self.subTest(index=index, y=y):
                    self.assertEqual(cli.valid_glb(io.BytesIO(glb), len(glb)), expected)
                    doc["buffers"][0]["uri"] = "data:;base64," + base64.b64encode(data).decode()
                    self.assertEqual(cli.valid_manifest(json.dumps(doc).encode(), embedded=False), expected)
                    doc["buffers"][0]["uri"] = path.name
                    path.write_bytes(data)
                    self.assertEqual(cli.valid_gltf_files(json.dumps(doc).encode(), {path.name: path}), expected)

    def test_unbacked_buffer_never_uploads_or_replaces_download(self):
        with tempfile.TemporaryDirectory() as directory, patch.object(cli, "request_json") as request:
            path = Path(directory) / "model.glb"
            broken = make_glb(manifest(buffers=[{"byteLength": 4}]))
            path.write_bytes(broken)
            for flag in ("--dry-run", "--confirm-upload"):
                self.assertEqual(invoke(["upload", str(path), flag])[0], 1)
            request.assert_not_called()
            path.write_bytes(b"existing")
            request.return_value = {"id": "3d_test", "status": "completed",
                                    "asset_url": "https://assets.example.test/model.glb"}
            response = io.BytesIO(broken)
            response.headers = {}
            with patch.object(cli.urllib.request, "build_opener") as opener:
                opener.return_value.open.return_value = response
                self.assertEqual(invoke(["download", "3d_test", "--output", str(path), "--overwrite"])[0], 1)
            self.assertEqual(path.read_bytes(), b"existing")
            self.assertEqual(list(path.parent.iterdir()), [path])


if __name__ == "__main__":
    unittest.main()
