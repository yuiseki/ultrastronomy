from ultrastronomy.vizier_response import patch_discovery_template, votable_query_complete


def test_votable_query_complete_requires_ok_status():
    assert votable_query_complete(
        '<VOTABLE><INFO name="QUERY_STATUS" value="OK"/></VOTABLE>'
    )


def test_votable_query_complete_rejects_overflow():
    body = (
        '<VOTABLE><INFO name="QUERY_STATUS" value="OVERFLOW"/>'
        '<RESOURCE><INFO name="QUERY_STATUS" value="OK"/></RESOURCE></VOTABLE>'
    )
    assert not votable_query_complete(body)


def test_votable_query_complete_rejects_nested_error():
    body = (
        '<VOTABLE><INFO name="QUERY_STATUS" value="OK"/>'
        '<RESOURCE><INFO name="QUERY_STATUS" value="ERROR"/></RESOURCE></VOTABLE>'
    )
    assert not votable_query_complete(body)


def test_votable_query_complete_rejects_missing_status_or_invalid_xml():
    assert not votable_query_complete("<VOTABLE/>")
    assert not votable_query_complete("not XML")


def test_new_hats_patch_template_checks_all_query_statuses():
    frozen = (
        '            query_status = root.find(".//INFO[@name=\'QUERY_STATUS\']")\n'
        '            inv_complete = root.tag == "VOTABLE" and not (\n'
        '                query_status is not None and query_status.attrib.get("value", "").upper() == "ERROR"\n'
        '            )'
    )
    template = patch_discovery_template(frozen)
    assert "votable_query_complete(root)" in template
    assert 'query_status.attrib.get("value", "").upper() == "ERROR"' not in template
