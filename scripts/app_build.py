import base64
import json
from contextlib import contextmanager
from dataclasses import dataclass


@contextmanager
def registrant_package(root):
    path = root / '.dart_tool' / 'package_config.json'
    original = path.read_bytes()
    config = json.loads(original)
    packages = config['packages']
    app = next(item for item in packages if item['name'] == 'duanju_app')
    packages.append({'name': 'app_plugin_registry', 'rootUri': 'flutter_build/',
                     'packageUri': './', 'languageVersion': app['languageVersion']})
    try:
        path.write_text(json.dumps(config), encoding='utf-8')
        yield
    finally:
        path.write_bytes(original)


@dataclass(frozen=True)
class BuildVariant:
    all_sources: bool = False

    @property
    def name(self):
        return '真果鉴' if self.all_sources else '红果鉴'

    @property
    def slug(self):
        return 'zhenguojian' if self.all_sources else 'hongguojian'

    @property
    def arguments(self):
        return ['--all-sources'] if self.all_sources else []

    @property
    def flutter_arguments(self):
        return ['--dart-define=ALL_SOURCES=' + str(self.all_sources).lower()]

    @property
    def linker_flags(self):
        return '-s -w -X duanjuapp/native/core.buildAllSources=' + str(self.all_sources).lower()

    @classmethod
    def from_dart_defines(cls, encoded):
        values = {}
        for item in encoded.split(','):
            if not item:
                continue
            key, separator, value = base64.b64decode(item, validate=True).decode('utf-8').partition('=')
            if separator:
                values[key] = value
        return cls(values.get('ALL_SOURCES') == 'true')


def add_variant_argument(parser):
    parser.add_argument('--all-sources', action='store_true',
                        help='构建包含全部站源的真果鉴；默认构建仅红果的红果鉴')
