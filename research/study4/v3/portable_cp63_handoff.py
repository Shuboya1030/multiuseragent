"""Verify the public CP63 release and prepare a fresh local-only recovery workspace."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import zipfile

from .prepare_cp63_runtime_recovery import build, publish_copy
from .prepare_fast_checkpoint_bridge import prepare as prepare_receiver
from .prepare_post_profile_resume import scalar_metadata
from .runtime_recovery import restore_members


ARTIFACTS = {
    "checkpoint-0000063-export.zip": (
        281509645, "feeea0819fb3a521c76b6524d4dd7457825167aa44b2b7a3ba9c18aee4864293"),
    "STUDY4_V3_CHECKPOINT_INPUTS_FIX1.zip": (
        21883474, "8abe7e77caa557af32210a3d4df021b5edd577dce50a4e99e1a7c283dfddb091"),
    "STUDY4_V3_CP63_RECOVERY_TOOLS_V2.zip": (
        13913, "efa5fc1ec9ec516e3eaf5d5ed5861424f26a7fe2dfc083905ee2671f8b02b01a"),
}
STATE = {"epoch": 9, "next_index": 0, "updates": 63}
DATA_LOCK = "e7bc6186e36f01e84f762533cb619666bd362f8e59ff962ffab19b68499cd14f"
SPLIT_LOCK = "cb0381e5a0690dfaa6f2c0f0d921901c575c1acac348aac91cafb9fe2744e187"


def local_path(value):
    path = Path(value).absolute()
    if os.name == "nt" and not str(path).startswith("\\\\?\\"):
        text = str(path)
        path = Path("\\\\?\\UNC\\" + text[2:] if text.startswith("\\\\") else "\\\\?\\" + text)
    return path


def digest(path):
    value = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            value.update(block)
    return value.hexdigest()


def verify_assets(directory):
    directory = local_path(directory)
    for name, (size, expected) in ARTIFACTS.items():
        path = directory / name
        if not path.is_file() or path.is_symlink() or path.stat().st_size != size or digest(path) != expected:
            raise ValueError("Missing or different release asset: " + name)
    checkpoint = directory / "checkpoint-0000063-export.zip"
    with zipfile.ZipFile(checkpoint) as bundle:
        prefix = "checkpoint-0000063/"
        checksums = json.loads(bundle.read(prefix + "CHECKSUMS.json"))
        members = [item.filename for item in bundle.infolist() if not item.is_dir()]
        if len(set(members)) != len(members) or set(members) != {
                prefix + name for name in checksums} | {prefix + "CHECKSUMS.json"}:
            raise ValueError("Checkpoint archive membership differs")
        for name, expected in checksums.items():
            value = hashlib.sha256()
            with bundle.open(prefix + name) as stream:
                for block in iter(lambda: stream.read(1024 * 1024), b""):
                    value.update(block)
            if value.hexdigest() != expected:
                raise ValueError("Checkpoint member differs: " + name)
        # Inspect pickle opcodes only; never unpickle optimizer/RNG on the receiving computer.
        state = scalar_metadata(bundle.read(prefix + "training.pt"))
        binding = json.loads(bundle.read(prefix + "BINDING.json"))
        if (state != STATE or binding["mode"] != "sanity" or binding["seed"] != 41
                or binding["micro_batch"] != 1 or binding["effective_batch"] != 32
                or binding["epochs"] != 100 or binding["data_lock_sha256"] != DATA_LOCK
                or binding["split_lock_sha256"] != SPLIT_LOCK):
            raise ValueError("Frozen CP63 state/configuration differs")
    inputs = directory / "STUDY4_V3_CHECKPOINT_INPUTS_FIX1.zip"
    verified = 0
    with zipfile.ZipFile(inputs) as bundle:
        for manifest, prefix in (("code/CODE_MANIFEST.json", "code/"),
                                 ("code/EXPECTED_GENERATED.json", "data/")):
            for name, expected in json.loads(bundle.read(manifest)).items():
                if hashlib.sha256(bundle.read(prefix + name)).hexdigest() != expected:
                    raise ValueError("Frozen source/data member differs: " + name)
                verified += 1
        for name, expected in binding["sources_sha256"].items():
            if hashlib.sha256(bundle.read("code/research/study4/v3/" + name)).hexdigest() != expected:
                raise ValueError("Checkpoint source binding differs: " + name)
        for name, expected in (("data/data/DATA_LOCK.json", DATA_LOCK),
                               ("data/split/SPLIT_LOCK.json", SPLIT_LOCK)):
            if hashlib.sha256(bundle.read(name)).hexdigest() != expected:
                raise ValueError("Checkpoint data/split lock differs")
    with zipfile.ZipFile(directory / "STUDY4_V3_CP63_RECOVERY_TOOLS_V2.zip") as bundle:
        tool_binding = json.loads(bundle.read("BINDING.json"))
        for name, expected in tool_binding["source_sha256"].items():
            if hashlib.sha256(bundle.read(name)).hexdigest() != expected:
                raise ValueError("Original recovery source differs: " + name)
    return {
        "schema": "v3-portable-cp63-readonly-verification-1",
        "state": state, "seed": 41, "mode": "sanity",
        "checkpoint_checksum_members": len(checksums),
        "frozen_manifest_entries_verified": verified,
        "pickle_executed": False, "training_gate_passed": False,
        "network_calls": 0, "installs": 0, "GPU_updates": 0,
    }


def prepare(directory, workspace):
    directory, workspace = local_path(directory), local_path(workspace)
    if workspace.exists() or workspace.is_symlink():
        raise FileExistsError("Use a new workspace; preserve prior attempts and partial files")
    verification = verify_assets(directory)
    workspace.mkdir(parents=True, exist_ok=False)
    receiver = workspace / "receiver"
    prepare_receiver(receiver)
    for name in ("checkpoint-0000063-export.zip", "STUDY4_V3_CHECKPOINT_INPUTS_FIX1.zip"):
        # New receipts certify actual local SHA/fsync copies, not fabricated historical ACKs.
        publish_copy(Path(directory) / name, receiver)
    frozen = workspace / "frozen"
    for prefix, destination in (("code/", frozen / "code"), ("data/", frozen / "data"),
                                 ("base_reference/", frozen / "base_reference")):
        restore_members(Path(directory) / "STUDY4_V3_CHECKPOINT_INPUTS_FIX1.zip", destination, prefix)
    result = build(receiver, receiver, workspace / "private-capsules")
    report = {
        "schema": "v3-portable-cp63-local-preparation-1",
        "verification": verification,
        "new_receiver": str(receiver),
        "frozen_code": str(frozen / "code"),
        "private_capsules": result["cells"],
        "new_tools": result["tools"],
        "new_capability_generated_not_printed": True,
        "original_release_TOOLS_preserved": True,
        "receiver_started": False,
        "training_started": False,
        "collision_policy": "Fresh exclusive local workspace; no old partials imported. Colab refuses existing later checkpoints/RESULT/source artifacts. Do not retry into a used attempt.",
        "next": "Start the bounded loopback receiver from this recovery source tree; use explicit new V4-or-later native-only audit before any training.",
    }
    path = workspace / "LOCAL_PREPARATION.json"
    with path.open("x", encoding="utf-8") as stream:
        json.dump(report, stream, indent=2)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("operation", choices=("verify", "prepare"))
    parser.add_argument("--assets", type=Path, required=True)
    parser.add_argument("--workspace", type=Path)
    args = parser.parse_args()
    if args.operation == "prepare":
        if args.workspace is None:
            parser.error("--workspace is required for prepare")
        result = prepare(args.assets, args.workspace)
    else:
        result = verify_assets(args.assets)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
