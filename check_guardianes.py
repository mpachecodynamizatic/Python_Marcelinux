"""Verificar Guardianes de la galaxia"""
from app import create_app
from models import Content
import json

app = create_app()
app.app_context().push()

contents = Content.query.filter(Content.title.like('%Guardianes%')).all()

for c in contents:
    if c.provider_summary and c.provider_summary != '[]':
        providers = json.loads(c.provider_summary)
        provider_names = [p['name'] for p in providers]
        print(f"{c.title}: {', '.join(provider_names)}")
    else:
        print(f"{c.title}: Sin plataformas")
