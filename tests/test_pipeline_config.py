from config.pipeline import enabled_stages

def test_pipeline_config(tmp_path):
    path = tmp_path / "pipeline.yaml"
    path.write_text("pipeline:\n  a: {enabled: true}\n  b: {enabled: false}\n", encoding="utf-8")
    assert enabled_stages(path) == {"a"}
