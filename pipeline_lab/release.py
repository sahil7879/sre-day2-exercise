import argparse
import re
from pathlib import Path
from zipfile import ZipFile

source = Path(__file__).resolve().parent
files = ("app.py", "settings.json")


def validate_version(version):
    if not re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+|run-[0-9]+-[0-9]+", version):
        raise SystemExit(f"Invalid training version: {version}")
    return version


def package(output, version):
    validate_version(version)
    output.mkdir(parents=True, exist_ok=True)
    bundle = output / f"ops-app-{version}.zip"
    with ZipFile(bundle, "x") as archive:
        for name in files:
            archive.write(source / name, name)
        archive.writestr("VERSION", version + "\n")
    print(bundle)


def activate(deploy_root, version):
    validate_version(version)
    target = deploy_root / "releases" / version
    if not all((target / name).is_file() for name in (*files, "VERSION")):
        raise SystemExit(f"Release is missing or incomplete: {version}")
    pending = deploy_root / "CURRENT.new"
    pending.write_text(version + "\n", encoding="utf-8")
    pending.replace(deploy_root / "CURRENT")
    print(f"Active release: {version}")


def deploy(bundle, deploy_root):
    with ZipFile(bundle) as archive:
        version = validate_version(archive.read("VERSION").decode().strip())
        target = deploy_root / "releases" / version
        target.mkdir(parents=True)
        for name in (*files, "VERSION"):
            (target / name).write_bytes(archive.read(name))
    activate(deploy_root, version)


parser = argparse.ArgumentParser()
commands = parser.add_subparsers(dest="command", required=True)
package_cmd = commands.add_parser("package")
package_cmd.add_argument("output", type=Path)
package_cmd.add_argument("version")
deploy_cmd = commands.add_parser("deploy")
deploy_cmd.add_argument("bundle", type=Path)
deploy_cmd.add_argument("root", type=Path)
activate_cmd = commands.add_parser("activate")
activate_cmd.add_argument("root", type=Path)
activate_cmd.add_argument("version")
args = parser.parse_args()
if args.command == "package":
    package(args.output, args.version)
elif args.command == "deploy":
    deploy(args.bundle, args.root)
else:
    activate(args.root, args.version)
