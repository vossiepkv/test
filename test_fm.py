#!/usr/bin/env python3
from scripts import wiki_tool
import pathlib

fm = wiki_tool.read_yaml_frontmatter(pathlib.Path('Wiki/Topics/llm-wiki-overview.md'))
print(fm)
