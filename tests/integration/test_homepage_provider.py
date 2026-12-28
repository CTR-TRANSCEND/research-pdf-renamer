"""Homepage names the active AI provider: NebulaUND (with a link) when selected."""

NEBULA_URL = "https://campus.und.edu/campus-services/uit/cio/nebula-und.html"


def test_homepage_mentions_nebula_und_with_link_when_active(app, client):
    app.config["LLM_PROVIDER"] = "nebula-und"
    html = client.get("/").get_data(as_text=True)
    assert f'href="{NEBULA_URL}"' in html
    assert "NebulaUND" in html


def test_homepage_omits_nebula_und_for_other_providers(app, client):
    app.config["LLM_PROVIDER"] = "lm-studio"
    html = client.get("/").get_data(as_text=True)
    assert NEBULA_URL not in html
    assert "Smart metadata extraction" in html
