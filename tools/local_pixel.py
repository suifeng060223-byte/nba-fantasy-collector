"""Build the standalone offline preview without a Shaper publishing workspace."""
import argparse
from pathlib import Path
import subprocess
import sys
import tempfile
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from build_shaper import build, VERSION


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    output = parser.parse_args().output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        build(root, True)
        with ZipFile(output / f'FC-{VERSION}-Pixel-preview.zip', 'w') as archive:
            for path in sorted(root.rglob('*')):
                if path.is_file():
                    info = ZipInfo(path.relative_to(root).as_posix())
                    archive.writestr(info, path.read_bytes(), compress_type=ZIP_DEFLATED)
    subprocess.run([sys.executable, Path(__file__).with_name('pixel_preview.py'), output], check=True)


if __name__ == '__main__':
    main()
