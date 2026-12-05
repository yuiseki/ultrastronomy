"""Helpers for deciding whether VizieR returned a complete VOTable."""

from __future__ import annotations

import xml.etree.ElementTree as ET


def votable_query_complete(body: str | ET.Element) -> bool:
    """Return true only when every VOTable query status explicitly says OK.

    HTTP success alone does not imply that a VizieR response is complete:
    the XML can contain nested ERROR or OVERFLOW status records.
    """
    if isinstance(body, ET.Element):
        root = body
    else:
        try:
            root = ET.fromstring(body)
        except ET.ParseError:
            return False

    if root.tag.rsplit("}", 1)[-1].upper() != "VOTABLE":
        return False

    statuses = [
        element.attrib.get("value", "").strip().upper()
        for element in root.iter()
        if element.tag.rsplit("}", 1)[-1].upper() == "INFO"
        and element.attrib.get("name", "").upper() == "QUERY_STATUS"
    ]
    return bool(statuses) and all(status == "OK" for status in statuses)


def patch_discovery_template(text: str) -> str:
    """Make a frozen historical discovery template use the strict status check."""
    old_start = '            query_status = root.find(".//INFO[@name=\'QUERY_STATUS\']")'
    old_end = '                query_status is not None and query_status.attrib.get("value", "").upper() == "ERROR"\n            )'
    start = text.find(old_start)
    end = text.find(old_end, start)
    if start < 0 or end < 0:
        raise ValueError("frozen HATS template lacks the expected VizieR completion check")
    end += len(old_end)
    replacement = (
        "            from ultrastronomy.vizier_response import votable_query_complete\n"
        "            inv_complete = votable_query_complete(root)"
    )
    return text[:start] + replacement + text[end:]
