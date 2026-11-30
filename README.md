# foundry-ontology-lint

CLI en Python (solo librería estándar) que revisa el **modelo de una ontología al estilo Palantir Foundry / AIP** antes de cargarlo en la plataforma. Es un **proyecto de práctica**: no se conecta a Foundry ni usa ninguna cuenta; trabaja sobre un JSON local que describe object types, propiedades y link types. Las reglas están basadas en las convenciones de la documentación pública y son aproximadas, no un reemplazo de la validación real de Foundry.

## Qué hace

- `validate`: chequea nombres (objetos en PascalCase, propiedades y links en lowerCamelCase), tipos base válidos, `primaryKey`/`titleKey` presentes y existentes, PK de tipo String o entero, duplicados, links a objetos inexistentes, cardinalidades `ONE`/`MANY`, choques entre nombre de link y propiedad. Devuelve código 1 si hay errores; avisa de objetos sin descripción o aislados.
- `diagram`: imprime un diagrama Mermaid `erDiagram`.
- `stubs`: genera dataclasses de Python por cada object type.
- `stats`: cuenta object types, propiedades y link types.

## Uso

Requiere Python 3.9+.

```bash
python3 -m ontolint validate examples/flota.json   # 0 errores
python3 -m ontolint validate examples/roto.json    # muestra 8 errores y termina con código 1
python3 -m ontolint diagram examples/flota.json
python3 -m ontolint stubs examples/flota.json > flota_models.py
python3 -m ontolint stats examples/flota.json
python3 -m unittest discover -s tests -t .
```

## Formato del modelo

Ver `examples/flota.json`: `objectTypes` (apiName, description, primaryKey, titleKey, properties[apiName, type]) y `linkTypes` (from, to, fromApiName, toApiName, fromCardinality, toCardinality).

## Limitaciones

Sin soporte para action types, interfaces ni funciones; no importa ni exporta desde Foundry.
