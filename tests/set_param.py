# SPDX-License-Identifier: LGPL-2.1-or-later
# SPDX-FileCopyrightText: 2026 Cyryl Sochacki
"""Ustawia parametr tekstowy w kopii user.cfg (tylko w katalogu testu):
python3 tests/set_param.py <user.cfg> BaseApp/Preferences/General Language English"""
import sys
import xml.etree.ElementTree as ET

cfg, path, name, value = sys.argv[1:5]
tree = ET.parse(cfg)
node = tree.getroot().find("FCParamGroup[@Name='Root']")
for part in path.split("/"):
    child = node.find("FCParamGroup[@Name='%s']" % part)
    if child is None:
        child = ET.SubElement(node, "FCParamGroup", Name=part)
    node = child
item = node.find("FCText[@Name='%s']" % name)
if item is None:
    item = ET.SubElement(node, "FCText", Name=name)
item.text = value
tree.write(cfg, encoding="utf-8", xml_declaration=True)
