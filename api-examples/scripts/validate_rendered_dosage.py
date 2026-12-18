#!/usr/bin/env python3

import json
import subprocess
import sys
import tempfile
from pathlib import Path


EXTENSION_URL = (
    "http://hl7.org/fhir/5.0/"
    "StructureDefinition/extension-MedicationDispense.renderedDosageInstruction"
)


def medication_dispenses(value):
    if isinstance(value, dict):
        if value.get("resourceType") == "MedicationDispense":
            yield value
        for child in value.values():
            yield from medication_dispenses(child)
    elif isinstance(value, list):
        for child in value:
            yield from medication_dispenses(child)


def validate_resource_file(path, dosage_script, temp_path):
    errors = []
    try:
        with path.open(encoding="utf-8") as file:
            resource = json.load(file)
    except (OSError, UnicodeError, json.JSONDecodeError) as error:
        return [f"{path}: could not read JSON ({error})"]

    for dispense in medication_dispenses(resource):
        extensions = dispense.get("extension", [])
        if not isinstance(extensions, list):
            errors.append(
                f"{path} (MedicationDispense/{dispense.get('id', 'unknown')}): "
                "extension is not an array"
            )
            continue

        for index, extension in enumerate(extensions, start=1):
            if not isinstance(extension, dict):
                continue
            if extension.get("url") != EXTENSION_URL:
                continue

            location = f"{path} (MedicationDispense/{dispense.get('id', 'unknown')}, extension {index})"
            expected = extension.get("valueMarkdown")
            if not isinstance(expected, str):
                errors.append(f"{location}: extension has no string valueMarkdown")
                continue

            with temp_path.open("w", encoding="utf-8") as file:
                json.dump(dispense, file, ensure_ascii=False)

            try:
                result = subprocess.run(
                    [sys.executable, str(dosage_script), str(temp_path)],
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                )
            except OSError as error:
                errors.append(f"{location}: could not run dosage conversion: {error}")
                continue
            if result.returncode:
                details = result.stderr.strip() or result.stdout.strip()
                errors.append(f"{location}: dosage conversion failed: {details}")
                continue

            actual = result.stdout
            if actual.endswith("\r\n"):
                actual = actual[:-2]
            elif actual.endswith("\n"):
                actual = actual[:-1]
            if actual != expected:
                errors.append(
                    f"{location}: valueMarkdown mismatch "
                    f"(expected {expected!r}, generated {actual!r})"
                )

    return errors


def main():
    if len(sys.argv) != 3:
        print(
            f"Usage: {Path(sys.argv[0]).name} <resources-directory> <dosage-script>",
            file=sys.stderr,
        )
        return 2

    resources_dir = Path(sys.argv[1])
    dosage_script = Path(sys.argv[2])
    if not resources_dir.is_dir():
        print(f"Error: resources directory not found: {resources_dir}", file=sys.stderr)
        return 2
    if not dosage_script.is_file():
        print(f"Error: dosage script not found: {dosage_script}", file=sys.stderr)
        return 2

    errors = []
    json_files = sorted(resources_dir.rglob("*.json"))
    with tempfile.TemporaryDirectory() as temp_dir:
        temp_path = Path(temp_dir) / "medication-dispense.json"
        for path in json_files:
            errors.extend(validate_resource_file(path, dosage_script, temp_path))

    if errors:
        print("Rendered dosage validation failed:")
        for error in errors:
            print(f"- {error}")
        return 1

    print(f"Rendered dosage validation passed ({len(json_files)} JSON files checked).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
