"""Rebuild the enclosure with FreeCAD's Python, then optionally render previews.

This launcher itself runs with ordinary Python. See README.md for examples.
"""
import argparse
import os
from pathlib import Path
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--freecad-python', default=os.environ.get('FREECAD_PYTHON'),
                        help='Python executable that can import FreeCAD and FreeCADGui')
    parser.add_argument('--runtime-root', type=Path,
                        help='Optional bundled FreeCAD usr directory (contains bin/ and lib/)')
    parser.add_argument('--output', type=Path, default=PROJECT / 'output/main-enclosure-v2-rebuild')
    parser.add_argument('--bracket', type=Path, default=PROJECT / 'output/deck-mount-v1/DeckBracket.step')
    parser.add_argument('--skip-previews', action='store_true', help='Skip the slower PNG renders')
    args = parser.parse_args()
    if not args.freecad_python:
        parser.error('Supply --freecad-python or set FREECAD_PYTHON; see README.md.')
    executable = Path(args.freecad_python).expanduser().absolute()
    if not executable.is_file():
        parser.error('FreeCAD Python executable does not exist: ' + str(executable))
    output = args.output.expanduser().resolve()
    bracket = args.bracket.expanduser().resolve()
    if output.exists() and any(output.iterdir()):
        parser.error('Choose an empty output directory; existing files will not be overwritten.')
    if not bracket.is_file():
        parser.error('Missing bracket STEP: ' + str(bracket))

    env = os.environ.copy()
    env['BOATSPEED_CASE_OUTPUT'] = str(output)
    env['BOATSPEED_BRACKET_STEP'] = str(bracket)
    cad_env = env.copy()
    runtime = args.runtime_root
    if runtime is None and (executable.parent.parent / 'lib/FreeCAD.so').is_file():
        runtime = executable.parent.parent
    if runtime is not None:
        runtime = runtime.expanduser().resolve()
        cad_env['PYTHONHOME'] = str(runtime)
        cad_env['PYTHONPATH'] = str(runtime / 'lib')
        cad_env['LD_LIBRARY_PATH'] = str(runtime / 'lib') + (
            os.pathsep + env['LD_LIBRARY_PATH'] if env.get('LD_LIBRARY_PATH') else '')
    # Qt still creates real native FreeCAD view providers, without showing a window.
    cad_env.setdefault('QT_QPA_PLATFORM', 'offscreen')
    subprocess.run([str(executable), '-c', 'import FreeCAD; import FreeCADGui'],
                   env=cad_env, check=True)
    if not args.skip_previews:
        subprocess.run([sys.executable, '-c', 'import numpy; import PIL'], check=True)
    output.mkdir(parents=True, exist_ok=True)

    def run(python, script, environment, *extra):
        print('Running ' + script, flush=True)
        subprocess.run([str(python), str(HERE / script), *extra], env=environment, check=True)

    run(executable, 'build_enclosure.py', cad_env)
    run(executable, 'build_button_fit_test.py', cad_env)
    run(executable, 'finish_freecad.py', cad_env)
    # A separate process reopens the native file and checks its GUI data and solids.
    run(executable, 'check_freecad.py', cad_env)
    run(sys.executable, 'export_support.py', env)
    if not args.skip_previews:
        run(sys.executable, 'make_previews.py', env)
    run(sys.executable, 'finalize_outputs.py', env)
    print('Rebuild complete: ' + str(output), flush=True)
    print('Check the real connectors and wiring; CAD checks do not certify physical fit.')


if __name__ == '__main__':
    main()
