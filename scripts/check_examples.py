#!/usr/bin/env python3
"""Check the example events against a compiled OCSF schema that includes physec.

Usage: python scripts/check_examples.py <compiled schema.json> <example file> [...]

The compiled schema is the output of `ocsf-schema-compiler <ocsf-schema> -e <physec>`.
For every event the check requires that its class exists, that every attribute it carries
(at any depth, through objects) is defined for that class or object, and that the class's
at_least_one constraint is met. Keys starting with "_" (comments) are skipped. Standard
library only.
"""
import json
import sys


def main() -> int:
    schema = json.load(open(sys.argv[1], encoding="utf-8"))
    classes = {c["uid"]: c for c in schema["classes"].values()}
    objects = schema["objects"]
    errors, count = [], 0

    def walk(value, attrs, path):
        if isinstance(value, list):
            for item in value:
                walk(item, attrs, path)
            return
        for key, item in value.items():
            if key.startswith("_"):
                continue
            attr = attrs.get(key)
            if attr is None:
                errors.append(f"{path}.{key}: not defined")
                continue
            object_type = attr.get("object_type")
            if object_type and isinstance(item, (dict, list)):
                obj = objects.get(object_type) or objects.get(object_type.split("/")[-1])
                walk(item, obj["attributes"], f"{path}.{key}")

    for name in sys.argv[2:]:
        events = json.load(open(name, encoding="utf-8"))
        for event in events if isinstance(events, list) else [events]:
            count += 1
            cls = classes.get(event.get("class_uid"))
            if cls is None:
                errors.append(f"{name}: no class {event.get('class_uid')}")
                continue
            walk(event, cls["attributes"], f"{name}:{cls['name']}")
            needed = (cls.get("constraints") or {}).get("at_least_one")
            if needed and not any(k in event for k in needed):
                errors.append(f"{name}:{cls['name']}: none of {needed}")

    for line in errors:
        print("error:", line)
    print(f"{count} example events checked, {len(errors)} error(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
