# Informe inicial de verificación defensiva

**Entorno**. Servidor HTTP en 127.0.0.1 con puerto efímero, SQLite temporal y datos de demostración. El arnés no admite destinos externos. Ejecutar `python3 harness.py` genera una captura nueva por salida estándar. [Registro original](antes.json) con reglas, observaciones, hora UTC, versión de Python y hashes del código.

**Resultado**. Pasaron F01–F05 y S01–S02. Fallaron cuatro requisitos de seguridad y el proceso devolvió 1.

| ID | Observación | Interpretación y criterio de cierre |
|---|---|---|
| S03 | Sin Content-Security-Policy en la portada | Falta una restricción explícita de scripts, formularios, objetos y marcos. Comprobar esas directivas en la respuesta HTML. |
| S04 | Sin X-Content-Type-Options en tres respuestas | Exigir nosniff en HTML, JSON y errores. |
| S05 | Sin Cache-Control en el registro y el error | Exigir no-store. La respuesta de éxito solo contiene un indicador y no devuelve el contacto. |
| S06 | Una solicitud sintética con origen distinto recibió 201. El total pasó de una fila a dos. | La API acepta ese origen. Repetir el caso y comprobar 403 sin una segunda inserción. |

S06 demuestra un comportamiento de la API bajo un cliente de prueba. No acredita que un navegador pueda completar una operación entre sitios. Las cabeceras ausentes son carencias de configuración. Estos resultados no demuestran explotación ni filtración de datos. La evaluación cubre controles predeterminados y no sustituye una prueba de penetración independiente.
