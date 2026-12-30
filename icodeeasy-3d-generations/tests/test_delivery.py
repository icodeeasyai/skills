"""Offline end-to-end checks for the shared 3D runner's paid and download paths."""
import base64
import errno
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
import urllib.parse
from unittest.mock import patch

from test_model3d_task import PNG, TRIANGLE, TRIANGLE_URI, cli, invoke, make_glb, triangle_manifest


class DeliveryTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.request = self.root / 'request.json'
        self.request.write_text('{"model":"tripo-p1","prompt":"cup"}')
        self.url = 'https://assets.example.test/files/'
        self.calls = []

    def deliver(self, main, files, *, run=False, overwrite=False, assets=None):
        output = self.root / ('model' + Path(main).suffix)
        task = dict(id="3d_model", status="completed", asset_url=self.url + main + "?v=new",
                    asset_format=Path(main).suffix[1:], assets=assets if assets is not None else [
                        dict(url=self.url + name + "?v=task", format=Path(name).suffix[1:]) for name in files
                    ])

        def open_asset(url, timeout):
            self.assertIsInstance(url, str)  # No account credentials on signed asset requests.
            self.assertTrue(url.startswith(self.url))
            name = urllib.parse.urlsplit(url).path.split('/')[-1]
            self.calls.append(name)
            data = files[name]
            if isinstance(data, Exception):
                raise data
            response = io.BytesIO(data)
            response.headers = {"Content-Length": str(len(data))}
            return response

        args = ['download', task['id']]
        if run:
            self.request.write_text(json.dumps(dict(operation='tripo-3d-format', source_task_id='3d_input',
                                                    options=dict(format=task['asset_format']))))
            args = ['run', '--request', str(self.request), '--confirm-paid']
        responses = [{'id': task['id'], 'status': 'queued'}, task] if run else [task]
        with patch.object(cli, 'request_json', side_effect=responses) as api, patch.object(cli.urllib.request, 'build_opener') as op:
            op.return_value.open.side_effect = open_asset
            code, result, _ = invoke(args + ['--output', str(output)] + (['--overwrite'] if overwrite else []))
            self.assertEqual(api.call_count, len(responses))
            self.assertEqual(sum('payload' in call.kwargs for call in api.call_args_list), int(run))
        if code:
            self.assertEqual(result.get('task_id'), task['id'])
            self.assertEqual(result['error']['stage'], 'download')
        return code, result

    def test_gltf_preserves_names_downloads_references_once_and_skips_unrelated_outputs(self):
        data = triangle_manifest('./mesh%2Ebin')
        data['images'] = [{'uri': 'color.png'}, {'uri': 'color.png'}]
        files = {'mesh.gltf': json.dumps(data).encode(), 'mesh.bin': TRIANGLE, 'color.png': PNG,
                 'extra.glb': make_glb()}
        for run in (True, False):
            self.calls.clear()
            code, result = self.deliver('mesh.gltf', files, run=run, overwrite=not run)
            self.assertEqual(code, 0, result)
            self.assertCountEqual(self.calls, ['mesh.gltf', 'mesh.bin', 'color.png'])
            self.assertEqual(Path(result['output']).read_bytes(), files['mesh.gltf'])
            self.assertCountEqual(result['sidecars'], [str(self.root / name) for name in ('mesh.bin', 'color.png')])
            for file in result['sidecars']:
                self.assertEqual(Path(file).read_bytes(), files[Path(file).name])
            self.assertFalse((self.root / 'extra.glb').exists())

    def test_obj_multiple_materials_and_texture_maps(self):
        files = {'cup.obj': b'mtllib ./cup.mtl glass.mtl\nv 0 0 0\nv 0 1 0\nv 1 0 0\nf 1 2 3\n',
                 'cup.mtl': b'newmtl blue\nmap_Kd -s 1 1 1 blue.png # diffuse\n',
                 'glass.mtl': b'newmtl glass\nbump -bm 0.4 ./blue.png\n', 'blue.png': PNG}
        for run in (True, False):
            self.calls.clear()
            code, result = self.deliver('cup.obj', files, run=run, overwrite=not run)
            self.assertEqual(code, 0, result)
            self.assertCountEqual(self.calls, list(files))
            self.assertEqual(len(result['sidecars']), 3)
            for name in ('cup.mtl', 'glass.mtl', 'blue.png'):
                self.assertEqual((self.root / name).read_bytes(), files[name])

    def test_gltf_referencing_only_a_texture_still_downloads_it(self):
        mesh = triangle_manifest(TRIANGLE_URI)
        mesh['images'] = [{'uri': 'paint.png'}]
        files = {'paint.gltf': json.dumps(mesh).encode(), 'paint.png': PNG}
        for run in (True, False):
            self.calls.clear()
            code, result = self.deliver('paint.gltf', files, run=run, overwrite=not run)
            self.assertEqual(code, 0, result)
            self.assertCountEqual(self.calls, list(files))
            self.assertEqual(result['sidecars'], [str(self.root / 'paint.png')])
            self.assertEqual((self.root / 'paint.png').read_bytes(), PNG)

    def test_texture_format_checks_include_structure_and_png_checksums(self):
        webp = base64.b64decode("UklGRiIAAABXRUJQVlA4IBYAAAAwAQCdASoBAAEADsD+JaQAA3AAAAAA")
        bad_png = bytearray(PNG)
        bad_png[bad_png.index(b'IDAT') + 4] ^= 1
        for fmt, body, allowed in [('png', PNG, True), ('jpeg', PNG, False), ('png', bad_png, False),
                                   ('webp', webp, True), ('webp', webp[:-1], False),
                                   ('webp', webp[:23] + b'\x00' + webp[24:], False)]:
            with self.subTest(fmt=fmt, allowed=allowed):
                stream = io.BytesIO(b'offset' + body + b'tail')
                self.assertEqual(cli.valid_texture_stream(stream, 6, len(body), fmt), allowed)

    def test_missing_short_or_interrupted_dependency_cannot_publish_a_partial_set(self):
        data = triangle_manifest('mesh.bin')
        data['images'] = [{'uri': 'color.png'}]
        main = json.dumps(data).encode()
        output = self.root / 'model.gltf'
        output.write_bytes(b'old')
        for bad in ({}, {'mesh.bin': bytes(35), 'color.png': PNG}, {'mesh.bin': TRIANGLE},
                    {'mesh.bin': b'<html>'.ljust(36), 'color.png': PNG}, {'mesh.bin': TRIANGLE, 'color.png': b'<html>'},
                    {'mesh.bin': TRIANGLE, 'color.png': TimeoutError()}):
            with self.subTest(bad=bad):
                code, result = self.deliver('mesh.gltf', {'mesh.gltf': main, **bad}, overwrite=True)
                self.assertEqual(code, 1, result)
                self.assertEqual(output.read_bytes(), b'old')
                self.assertCountEqual(self.root.iterdir(), [output, self.request])

    def test_sidecars_must_come_from_unique_matching_task_assets(self):
        for uri in ('../mesh.bin', 'sub/mesh.bin', '%2e%2e%2fmesh.bin', 'https://example.com/mesh.bin', 'a\\mesh.bin'):
            files = {'mesh.gltf': json.dumps(triangle_manifest(uri)).encode(), 'mesh.bin': TRIANGLE}
            self.assertEqual(self.deliver('mesh.gltf', files)[0], 1)
        files = {'mesh.gltf': json.dumps(triangle_manifest('mesh.bin')).encode(), 'mesh.bin': TRIANGLE}
        item = dict(url=self.url + 'mesh.bin', format='bin')
        for assets in ([item, item], [dict(item, format='png')], [dict(item, format='bogus.bin')],
                       [dict(item, url=self.url + 'Mesh.bin')], [dict(item, url=self.url + 'other/mesh.bin')],
                       [dict(item, url='https://other.example.test/files/mesh.bin')],
                       [dict(item, url='http://example.com/mesh.bin')]):
            self.assertEqual(self.deliver('mesh.gltf', files, assets=assets)[0], 1)
        self.assertEqual(set(self.calls), {'mesh.gltf'})
        self.assertFalse((self.root / 'model.gltf').exists())

    def test_embedded_gltf_with_unrelated_outputs_uses_only_the_primary(self):
        files = {'mesh.gltf': json.dumps(triangle_manifest(TRIANGLE_URI)).encode(), 'other.bin': TRIANGLE}
        code, result = self.deliver('mesh.gltf', files)
        self.assertEqual(code, 0, result)
        self.assertEqual(self.calls, ['mesh.gltf'])
        self.assertEqual(result['sidecars'], [])
        flagged = [dict(url=self.url + 'mesh.gltf', format='gltf', requires_sidecars=True)]
        self.assertEqual(self.deliver('mesh.gltf', files, assets=flagged, overwrite=True)[0], 1)

    def test_dependency_cannot_be_substituted_with_a_local_symlink(self):
        target = self.root / 'other.bin'
        target.write_bytes(TRIANGLE)
        symlink = self.root / 'mesh.bin'
        try:
            symlink.symlink_to(target)
        except OSError:
            self.skipTest('symlinks unavailable')
        files = {'mesh.gltf': json.dumps(triangle_manifest('mesh.bin')).encode(), 'mesh.bin': TRIANGLE}
        self.assertEqual(self.deliver('mesh.gltf', files, overwrite=True)[0], 1)
        self.assertTrue(symlink.is_symlink())
        self.assertFalse((self.root / 'model.gltf').exists())

    def test_obj_rejects_missing_library_and_unresolved_maps(self):
        for obj in (b'usemtl blue\nv 1 2 3\n', b'mtllib \\\ncup.mtl\nv 1 2 3\n'):
            self.assertEqual(self.deliver('cup.obj', {'cup.obj': obj})[0], 1)
        for material in (b'newmtl a\nmap_Kd ../color.png\n', b'newmtl a\nmap_Kd -unknown 1 color.png\n',
                         b'newmtl a\nnorm\n', b'map_Kd color.png\n'):
            files = {'cup.obj': b'mtllib cup.mtl\nv 1 2 3\n', 'cup.mtl': material, 'color.png': PNG}
            self.assertEqual(self.deliver('cup.obj', files, run=True)[0], 1)
            self.assertCountEqual(self.root.iterdir(), [self.request])

    def test_combined_file_limit_leaves_no_partial_outputs(self):
        files = {'cup.obj': b'mtllib cup.mtl\nv 1 2 3\n', 'cup.mtl': b'newmtl blue\n'}
        with patch.object(cli, 'MAX_DOWNLOAD', sum(map(len, files.values())) - 1):
            self.assertEqual(self.deliver('cup.obj', files)[0], 1)
        self.assertCountEqual(self.root.iterdir(), [self.request])

    def test_obj_checks_material_names_and_face_indices(self):
        mesh = b'mtllib cup.mtl\nv 0 0 0\nv 1 0 0\nv 0 1 0\nvn 0 0 1\n'
        for part in (b'usemtl missing\n', b'f 1 2 4\n', b'f 0 1 2\n', b'f 1/1 2/1 3/1\n', b'f -1 -2 -4\n'):
            files = {'cup.obj': mesh + part, 'cup.mtl': b'newmtl blue cup\n'}
            self.assertEqual(self.deliver('cup.obj', files)[0], 1)
        files = {'cup.obj': mesh + b'usemtl blue cup\nf 1//1 2//1 -1//1\n', 'cup.mtl': b'newmtl blue cup\n'}
        self.assertEqual(self.deliver('cup.obj', files)[0], 0)

    def test_two_publishers_cannot_reuse_uncommitted_dependencies(self):
        output = self.root / 'model.gltf'
        source = self.root / 'staged'
        source.mkdir()
        model, data = source / 'model.gltf', source / 'mesh.bin'
        model.write_bytes(json.dumps(triangle_manifest(data.name)).encode())
        data.write_bytes(TRIANGLE)
        original = os.link

        def nested(src, dest):
            if Path(dest) == output:
                with self.assertRaises(cli.OperationError):
                    cli.publish_files(model, self.root / 'second.gltf', [data], False)
                raise FileExistsError()
            original(src, dest)

        with patch.object(os, 'link', side_effect=nested), self.assertRaises(FileExistsError):
            cli.publish_files(model, output, [data], False)
        self.assertCountEqual(self.root.iterdir(), [self.request, source])
        cli.publish_files(model, output, [data], False)
        self.assertEqual(output.read_bytes(), model.read_bytes())
        self.assertEqual((self.root / data.name).read_bytes(), TRIANGLE)

    def test_missing_obj_material_or_map_never_reports_success(self):
        files = {'cup.obj': b'mtllib cup.mtl\nv 0 0 0\nv 0 1 0\nv 1 0 0\nf 1 2 3\n'}
        self.assertEqual(self.deliver('cup.obj', files, run=True)[0], 1)
        files['cup.mtl'] = b'newmtl cup\nmap_Kd color.png\n'
        self.assertEqual(self.deliver('cup.obj', files)[0], 1)
        self.assertCountEqual(self.root.iterdir(), [self.request])

    def test_overwrite_never_clobbers_another_models_dependencies(self):
        sidecar = self.root / 'mesh.bin'
        sidecar.write_bytes(b'another task')
        files = {'mesh.gltf': json.dumps(triangle_manifest('mesh.bin')).encode(), 'mesh.bin': TRIANGLE}
        for overwrite in (False, True):
            code, result = self.deliver('mesh.gltf', files, overwrite=overwrite)
            self.assertEqual(code, 1, result)
            self.assertIn('directory', result['error']['message'])
            self.assertEqual(sidecar.read_bytes(), b'another task')
            self.assertFalse((self.root / 'model.gltf').exists())

    def test_filesystem_without_hard_links_and_late_output_conflict(self):
        files = {'mesh.gltf': json.dumps(triangle_manifest('mesh.bin')).encode(), 'mesh.bin': TRIANGLE}
        output = self.root / 'model.gltf'
        original = os.link

        def race(src, dest):
            if Path(dest) == output:
                output.write_bytes(b'concurrent')
            original(src, dest)

        with patch.object(os, 'link', side_effect=race):
            self.assertEqual(self.deliver('mesh.gltf', files)[0], 1)
            self.assertEqual(output.read_bytes(), b'concurrent')
            self.assertFalse((self.root / 'mesh.bin').exists())
        output.unlink()
        with patch.object(os, 'link', side_effect=OSError(errno.ENOTSUP, 'links unavailable')):
            self.assertEqual(self.deliver('mesh.gltf', files)[0], 0)
            self.assertEqual(output.read_bytes(), files['mesh.gltf'])
            self.assertEqual((self.root / 'mesh.bin').read_bytes(), files['mesh.bin'])

    def test_only_explicit_confirmations_and_complete_flags_are_accepted(self):
        for cmd in ('create', 'run'):
            for flag in ('--confirm-p', '--confirm-pa', '--confirm-c', '--max-price=1.5'):
                with self.subTest(command=cmd, flag=flag), patch.object(cli, 'request_json', side_effect=AssertionError):
                    with self.assertRaises(SystemExit) as err:
                        invoke([cmd, '--request', str(self.request), flag])
                    self.assertEqual(err.exception.code, 2)

        for args in (["upload", "example.glb", "--confirm-u"], ["--trust-c", "models"]):
            with patch.object(cli, "request_json", side_effect=AssertionError), self.assertRaises(SystemExit) as err:
                invoke(args)
            self.assertEqual(err.exception.code, 2)

    def test_price_header_sent_verbatim_and_oversized_decimal_rejected(self):
        for amount in ('1.2300', '2.999999999999999999', '1e-5', '1.' + '0' * 2046, '1.' + '0' * 2047):
            with patch.object(cli, 'request_json', return_value={'id': '3d_abc', 'status': 'processing'}) as send:
                code, _, _ = invoke(['create', '--confirm-paid', '--request', str(self.request), '--max-price-rmb', amount])
                if len(amount) > 2048:
                    self.assertEqual(code, 1)
                    send.assert_not_called()
                else:
                    self.assertEqual(code, 0)
                    self.assertEqual(send.call_args.kwargs['max_price_rmb'], amount)

if __name__ == '__main__':
    unittest.main()
