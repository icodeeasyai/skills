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

from test_model3d_task import PNG, TRIANGLE, TRIANGLE_URI, archive, cli, invoke, make_glb, triangle_manifest


class DeliveryTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.request = self.root / 'request.json'
        self.request.write_text('{"model":"tripo-p1","prompt":"cup"}')
        self.url = 'https://assets.example.test/files/'
        self.calls = []

    def deliver(self, main, files, *, run=False, overwrite=False, assets=None, operation='tripo-3d-format'):
        output = self.root / ('model' + Path(main).suffix)
        task = dict(id="3d_model", model=operation, status="completed", asset_url=self.url + main + "?v=new",
                    asset_format=Path(main).suffix[1:], assets=assets if assets is not None else [
                        dict(url=self.url + name + "?v=task", format=Path(name).suffix[1:]) for name in files
                    ])

        def open_asset(url, timeout):
            self.assertIsInstance(url, str)  # No account credentials on signed asset requests.
            self.assertTrue(url.startswith(self.url))
            name = urllib.parse.unquote(urllib.parse.urlsplit(url).path).split('/')[-1]
            self.calls.append(name)
            data = files[name]
            if isinstance(data, Exception):
                raise data
            response = io.BytesIO(data)
            response.headers = {"Content-Length": str(len(data))}
            return response

        args = ['download', task['id']]
        if run:
            payload = dict(operation=operation, source_task_id='3d_input')
            if operation == 'tripo-3d-format':
                fmt = 'obj' if task['asset_format'] == 'zip' else task['asset_format']
                payload['options'] = dict(format=fmt)
            self.request.write_text(json.dumps(payload))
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

    def test_zip_ignores_finder_metadata_but_requires_an_actual_obj(self):
        metadata = {'__MACOSX/mesh/._cup.obj': b'\x00\x05\x16\x07\x00\x02\x00\x00Mac OS X'}
        mesh = b'v 0 0 0\nv 0 1 0\nv 1 0 0\nf 1 2 3\n'
        valid = archive({**metadata, 'mesh/cup.OBJ': mesh})
        for run in (True, False):
            code, result = self.deliver('cup.zip', {'cup.zip': valid}, run=run, overwrite=not run)
            self.assertEqual(code, 0, result)
            self.assertEqual(Path(result['output']).read_bytes(), valid)
        for invalid in ({'__MACOSX/._cup.obj': mesh}, {**metadata, 'mesh/cup.obj': b'<html>bad</html>'}):
            code, result = self.deliver('cup.zip', {'cup.zip': archive(invalid)}, run=True, overwrite=True)
            self.assertEqual(code, 1, result)
            self.assertEqual((self.root / 'model.zip').read_bytes(), valid)

    def test_stl_accepts_unnamed_solids_and_whitespace_between_tokens(self):
        for header in (b'solid\nfacet normal ', b'solid cup\n facet  normal ',
                       b'  \r\nSOLID\tcup\r\n  FACET\n\tNORMAL\t'):
            data = (header + b'0 0 1\nouter loop\nvertex 0 0 0\nvertex 1 0 0\nvertex 0 1 0\n'
                    b'endloop\nendfacet\nendsolid\n')
            for run in (True, False):
                with self.subTest(header=header, run=run):
                    code, result = self.deliver('cup.stl', {'cup.stl': data}, run=run, overwrite=True)
                    self.assertEqual(code, 0, result)
                    self.assertEqual(Path(result['output']).read_bytes(), data)
        for invalid in (b'solidified\nfacet normal 0 0 1\n', b'solid\nfacet normals 0 0 1\n'):
            code, result = self.deliver('cup.stl', {'cup.stl': invalid}, overwrite=True)
            self.assertEqual(code, 1, result)

    def test_primary_url_wins_over_manifest_order_and_unrelated_models(self):
        files = {'alt.gltf': json.dumps(triangle_manifest('other.bin')).encode(), 'other.bin': TRIANGLE,
                 'mesh.gltf': json.dumps(triangle_manifest('mesh.bin')).encode(), 'mesh.bin': TRIANGLE}
        assets = [dict(url=self.url + name + '?v=task', format=Path(name).suffix[1:],
                       requires_sidecars=name.endswith('.gltf')) for name in files]
        assets[0]['partial'] = True
        code, result = self.deliver('mesh.gltf', files, assets=assets)
        self.assertEqual(code, 0, result)
        self.assertEqual(self.calls, ['mesh.gltf', 'mesh.bin'])
        self.assertEqual(result['sidecars'], [str(self.root / 'mesh.bin')])
        self.assertEqual(Path(result['output']).read_bytes(), files['mesh.gltf'])

    def split_assets(self, *names):
        return [dict(url=self.url + name + '?v=task', format=Path(name).suffix[1:],
                     partial=Path(name).suffix in ('.glb', '.obj', '.gltf')) for name in names]

    def test_encoded_object_keys_download_the_complete_part_set_and_referenced_files(self):
        self.url = 'https://assets.example.test/generated-x%2Fmodel3d%2F3d_model%2Ffiles%2F'
        obj = b'mtllib paint.mtl\nv 0 0 0\nv 1 0 0\nv 0 1 0\nf 1 2 3\n'
        files = {'head.obj': obj, 'body.obj': b'# body\n' + obj,
                 'paint.mtl': b'newmtl clay\nmap_Kd paint.png\n', 'paint.png': PNG}
        for run in (True, False):
            self.calls.clear()
            code, result = self.deliver('body.obj', files, assets=self.split_assets(*files),
                                        operation='hy-3d-component', run=run, overwrite=not run)
            self.assertEqual(code, 0, result)
            self.assertCountEqual(self.calls, list(files))
            self.assertCountEqual(result['sidecars'], [str(self.root / n) for n in files if n != 'body.obj'])
            self.assertEqual(Path(result['output']).read_bytes(), files['body.obj'])

    def test_encoded_object_keys_resolve_only_exact_task_siblings(self):
        self.url = 'https://assets.example.test/generated-x%2fmodel3d%2f3d_model%2f' + 'ab' * 16 + '%2ffiles%2f'
        files = {'mesh.gltf': json.dumps(triangle_manifest('mesh.bin')).encode(), 'mesh.bin': TRIANGLE}
        item = dict(url=self.url + 'mesh.bin?rev=1', format='bin')
        for url in (self.url.replace('3d_model', '3d_other') + 'mesh.bin',
                    self.url.replace('ab' * 16, '00' * 16) + 'mesh.bin',
                    self.url.replace('ab' * 16 + '%2f', '') + 'mesh.bin',
                    self.url.replace('generated-x', 'generated-y') + 'mesh.bin',
                    self.url.replace('assets.', 'secondary.') + 'mesh.bin',
                    self.url + 'sub%2fmesh.bin', self.url + 'MESH.bin', self.url + 'mesh%252Ebin',
                    self.url.replace('%2f', '/') + 'mesh.bin'):
            with self.subTest(url=url):
                self.assertEqual(self.deliver('mesh.gltf', files, assets=[dict(item, url=url)])[0], 1)
        self.assertEqual(self.deliver('mesh.gltf', files, assets=[item, dict(item, url=self.url + 'mesh.bin?rev=2')])[0], 1)
        self.assertEqual(set(self.calls), {'mesh.gltf'})
        self.assertFalse((self.root / 'model.gltf').exists())
        code, result = self.deliver('mesh.gltf', files, assets=[item])
        self.assertEqual(code, 0, result)
        self.assertEqual((self.root / 'mesh.bin').read_bytes(), TRIANGLE)

    def test_arbitrary_encoded_paths_do_not_authorize_model_dependencies(self):
        files = {'mesh.gltf': json.dumps(triangle_manifest('mesh.bin')).encode(), 'mesh.bin': TRIANGLE}
        for encoded in ('unrelated%2ffiles%2f', 'generated%2fmodel3d%2f3d_model%2ffiles%2fother%2f',
                        'generated%2fmodel3d%2f3d_model%2ffiles%2f..%2f', 'dir/files%2f'):
            self.url = 'https://assets.example.test/' + encoded
            self.assertEqual(self.deliver('mesh.gltf', files)[0], 1)
        self.assertEqual(set(self.calls), {'mesh.gltf'})

    def test_completed_hunyuan_tasks_remain_downloadable_after_retirement(self):
        files = {'model.glb': make_glb()}
        for model in ('hy-3d-3.0', 'hy-3d-3.1', 'hy-3d-express', 'hy-3d-texture', 'hy-3d-retopology', 'hy-3d-uv'):
            with self.subTest(model=model):
                self.calls.clear()
                code, result = self.deliver('model.glb', files, operation=model, overwrite=True)
                self.assertEqual(code, 0, result)
                self.assertEqual(result['model'], model)
                self.assertEqual(self.calls, ['model.glb'])
                self.assertEqual(Path(result['output']).read_bytes(), files['model.glb'])

    def test_legacy_hunyuan_component_saves_all_eight_unmarked_glbs(self):
        files = {f'part-{i}.glb': make_glb() for i in range(8)}
        for separator in ('%2F', '/'):
            self.url = 'https://assets.example.test/' + separator.join(('generated-x', 'model3d', '3d_model', 'files', ''))
            self.calls.clear()
            code, result = self.deliver('part-3.glb', files, operation='hy-3d-component', overwrite=True)
            self.assertEqual(code, 0, result)
            self.assertCountEqual(self.calls, list(files))
            self.assertCountEqual(result['sidecars'], [str(self.root / n) for n in files if n != 'part-3.glb'])
            for path in [result['output'], *result['sidecars']]:
                self.assertEqual(Path(path).read_bytes(), make_glb())

    def test_legacy_component_fallback_excludes_other_operations_formats_and_explicit_flags(self):
        files = {'main.glb': make_glb(), 'other.glb': make_glb()}
        assets = [dict(url=self.url + name, format='glb') for name in files]
        for operation, extra in [('hy-3d-component', [dict(url=self.url + 'preview.png', format='png')]),
                                 ('hy-3d-component', [dict(url=self.url + 'a.glb', format='glb', partial=False)]),
                                 ('hy-3d-component', [dict(url=self.url + 'a.glb', format='glb', auxiliary=True)]),
                                 ('hy-3d-uv', []), ('hy-3d-texture', [dict(format='obj', url='')])]:
            self.calls.clear()
            code, result = self.deliver('main.glb', files, operation=operation, assets=assets + extra, overwrite=True)
            self.assertEqual(code, 0, result)
            self.assertEqual(self.calls, ['main.glb'])
            self.assertEqual(result['sidecars'], [])

    def test_partial_primary_saves_sibling_models_and_shared_material_once(self):
        obj = b'mtllib paint.mtl\nusemtl clay\nv 0 0 0\nv 1 0 0\nv 0 1 0\nf 1 2 3\n'
        files = {'body.obj': b'# body\n' + obj, 'head.obj': b'# head\n' + obj,
                 'paint.mtl': b'newmtl clay\nmap_Kd paint.png\n', 'paint.png': PNG}
        assets = self.split_assets(*files, 'extra.obj', 'alternate.glb')
        assets[-2]['auxiliary'] = True
        for run in (True, False):
            self.calls.clear()
            code, result = self.deliver('head.obj', files, assets=assets, operation='hy-3d-component',
                                        run=run, overwrite=not run)
            self.assertEqual(code, 0, result)
            self.assertCountEqual(self.calls, list(files))
            self.assertEqual(Path(result['output']).read_bytes(), files['head.obj'])
            self.assertCountEqual(result['sidecars'], [str(self.root / k) for k in files if k != 'head.obj'])
            for filename in result['sidecars']:
                self.assertEqual(Path(filename).read_bytes(), files[Path(filename).name])

    def test_partial_gltf_validates_each_models_own_dependencies(self):
        files = {'head.gltf': json.dumps(triangle_manifest('head.bin')).encode(), 'head.bin': TRIANGLE,
                 'body.gltf': json.dumps(triangle_manifest('body.bin')).encode(), 'body.bin': TRIANGLE}
        assets = self.split_assets(*files)
        for item in assets:
            if item['format'] == 'gltf':
                item['requires_sidecars'] = True
        code, result = self.deliver('head.gltf', files, assets=assets, operation='hy-3d-component')
        self.assertEqual(code, 0, result)
        self.assertCountEqual(self.calls, list(files))
        self.assertCountEqual(result['sidecars'], [str(self.root / k) for k in files if k != 'head.gltf'])
        for filename in [result['output'], *result['sidecars']]:
            Path(filename).unlink()
        for bad in (b'too short', TimeoutError()):
            files['body.bin'] = bad
            code, result = self.deliver('head.gltf', files, assets=assets, operation='hy-3d-component')
            self.assertEqual(code, 1, result)
            self.assertCountEqual(self.root.iterdir(), [self.request])

    def test_partial_download_requires_a_complete_unambiguous_set_and_shared_byte_budget(self):
        files = {'head.glb': make_glb(), 'body.glb': make_glb()}
        assets = self.split_assets(*files)
        for bad in (assets[:1], assets + assets[1:], self.split_assets('head.glb', 'model.glb'),
                    self.split_assets('head.glb', 'other/body.glb')):
            code, result = self.deliver('head.glb', files, assets=bad, operation='hy-3d-component', overwrite=True)
            self.assertEqual(code, 1, result)
            self.assertCountEqual(self.root.iterdir(), [self.request])
        with patch.object(cli, 'MAX_DOWNLOAD', 2 * len(make_glb()) - 1):
            code, result = self.deliver('head.glb', files, assets=assets, operation='hy-3d-component')
            self.assertEqual(code, 1, result)
            self.assertCountEqual(self.root.iterdir(), [self.request])
        code, result = self.deliver('head.glb', files, assets=assets, operation='hy-3d-component')
        self.assertEqual(code, 0, result)
        self.assertEqual(result['sidecars'], [str(self.root / 'body.glb')])

    def test_companion_case_conflict_never_reports_a_nonportable_delivery(self):
        for main, files, sidecar in (
                ('mesh.gltf', {'mesh.gltf': json.dumps(triangle_manifest('mesh.bin')).encode(),
                               'mesh.bin': TRIANGLE}, 'mesh.bin'),
                ('mesh.obj', {'mesh.obj': b'mtllib paint.mtl\nv 0 0 0\nv 1 0 0\nv 0 1 0\nf 1 2 3\n',
                              'paint.mtl': b'newmtl white\nmap_Kd paint.png\n', 'paint.png': PNG}, 'paint.mtl')):
            conflict = self.root / sidecar.upper()
            conflict.write_bytes(files[sidecar])
            for overwrite in (False, True):
                with self.subTest(main=main, overwrite=overwrite):
                    code, result = self.deliver(main, files, overwrite=overwrite)
                    self.assertEqual(code, 1, result)
                    self.assertIn('directory', result['error']['message'])
                    self.assertNotIn('output', result)
                    self.assertEqual(conflict.read_bytes(), files[sidecar])
                    self.assertCountEqual(self.root.iterdir(), [conflict, self.request])
            conflict.unlink()
            code, result = self.deliver(main, files)
            self.assertEqual(code, 0, result)
            self.assertIn(sidecar, [p.name for p in self.root.iterdir()])
            for filename in [result['output'], *result['sidecars']]:
                Path(filename).unlink()

    def test_late_case_conflict_keeps_the_existing_model_and_rolls_back_new_files(self):
        files = {'mesh.gltf': json.dumps(triangle_manifest('mesh.bin')).encode(), 'mesh.bin': TRIANGLE}
        output = self.root / 'model.gltf'
        output.write_bytes(b'previous model')
        other = self.root / 'MESH.BIN'
        original = os.link

        def concurrent_link(src, dest):
            if Path(dest).name == 'mesh.bin':
                other.write_bytes(TRIANGLE)
            original(src, dest)

        with patch.object(os, 'link', side_effect=concurrent_link):
            code, result = self.deliver('mesh.gltf', files, overwrite=True)
        self.assertEqual(code, 1, result)
        self.assertEqual(output.read_bytes(), b'previous model')
        self.assertEqual(other.read_bytes(), TRIANGLE)
        self.assertCountEqual(self.root.iterdir(), [output, other, self.request])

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
