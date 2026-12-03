from pathlib import Path
root = Path(__file__).resolve().parent
for file in ['theme/pensioner-kallyan/style.css','theme/pensioner-kallyan/templates/index.html','theme/pensioner-kallyan/theme.json','plugin/pks-demo/pks-demo.php','plugin/pks-demo/content.json']:
    assert (root / file).is_file(), file
