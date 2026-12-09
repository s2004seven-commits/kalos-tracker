# Auditoría de datos (Kalos Tracker)

Usar en cada bloque (5-15 zonas) antes de dar por completo.

## Flujo por bloque
1. Elegir bloque (ciudad/ruta/cueva) y listar IDs afectados.
2. Cruzar fuentes (mínimo 2, ideal 4):
   - Serebii (encuentros/ítems/TMs por zona)
   - Bulbapedia (progresión, regalos, eventos, diferencias de versión)
   - Wikidex (nombres ES oficiales/localizados)
   - Pokéxperto (contraste guía ES)
3. Priorizar datos de la edición del juego activo (Emerald vs RS, X/Y).
4. Editar `index.html` (solo el bloque).
5. Validar:
   - `python tools/validate_tracker.py`
   - `node --check` del bloque `<script>` principal
   - smoke DOM (abrir, cambiar juego, revisar conteos/render)
6. Commit pequeño por bloque auditado (mensaje indica zona).
7. No push/deploy a `main` hasta confirmación del usuario.

## Reglas de datos
- No inventar ítems/encuentros/porcentajes.
- Si hay conflicto entre fuentes: registrar en commit/nota y elegir la fuente más específica para la edición.
- Mantener IDs estables (`loc-*`, `i-*`, `er-*`) para no romper progreso guardado.
- Nombres ES consistentes con el resto del tracker.

## Sospechas típicas
- Ciudades/pueblos con muy pocos ítems.
- Zonas con 0 ítems y 0 mons (confirmar si realmente vacío).
- Mons referenciados que no existen en la Pokédex del juego.
- IDs duplicados.
