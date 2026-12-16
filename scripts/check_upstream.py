#!/usr/bin/env python3
"""Read public release and commit metadata for the maintenance audit."""
import json
import sys
from urllib.request import Request, urlopen

CHECKS = {
    "RenderCV stable": ("rendercv/rendercv/releases/latest", "tag_name"),
    "RenderCV official Skill": ("rendercv/rendercv-skill/commits/main", "sha"),
    "Career Ops stable": ("career-ops-hq/career-ops/releases/latest", "tag_name"),
    "Career Ops main": ("career-ops-hq/career-ops/commits/main", "sha"),
    "Agent Skills specification": ("agentskills/agentskills/commits/main", "sha"),
}


def main():
    status = 0
    for name, (path, field) in CHECKS.items():
        request = Request("https://api.github.com/repos/" + path, headers={"Accept": "application/vnd.github+json"})
        try:
            with urlopen(request, timeout=10) as response:
                print(f"{name}: {json.load(response)[field]}")
        except (OSError, ValueError, KeyError) as exc:
            print(f"{name} could not be checked ({type(exc).__name__})", file=sys.stderr)
            status = 1
    return status


if __name__ == "__main__":
    sys.exit(main())
