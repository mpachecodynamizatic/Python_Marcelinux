"""Obtener plataformas únicas de la base de datos"""
from app import create_app
from models import Content
import json

app = create_app()
app.app_context().push()

platforms = set()

contents = Content.query.filter(
    Content.provider_summary != None,
    Content.provider_summary != '[]'
).all()

for c in contents:
    try:
        providers = json.loads(c.provider_summary)
        for p in providers:
            name = p.get('name') if isinstance(p, dict) else p
            if name:
                platforms.add(name.strip())
    except:
        pass

print("Plataformas únicas encontradas:")
for p in sorted(platforms):
    print(f"  - {p}")
