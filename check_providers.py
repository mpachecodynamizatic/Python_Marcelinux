"""Verificar que los providers se guardaron correctamente"""
from app import create_app
from models import Content
import json

app = create_app()
app.app_context().push()

# Obtener contenidos con plataformas
contents_with_providers = Content.query.filter(
    Content.provider_summary != None,
    Content.provider_summary != '[]'
).limit(10).all()

print(f"Contenidos con plataformas: {len(contents_with_providers)}\n")

for c in contents_with_providers:
    providers = json.loads(c.provider_summary)
    provider_names = [p['name'] for p in providers]
    print(f"- {c.title}: {', '.join(provider_names)}")
