# Desarrollo guiado por especificaciones

1. Identifica la regla en specs/criterios.json y su escenario en specs/diseno.md. Antes de ampliar el alcance, actualiza ambos y escribe la prueba.
2. Mantén los datos de demostración separados de los contactos locales. Usa solo datos ficticios en pruebas.
3. Ejecuta python harness.py y revisa cada resultado. El arnés debe fallar si falta una prueba o si se incumple una regla.
4. Conserva la evidencia inicial. Tras cada corrección, repite los mismos casos con una base temporal nueva y compara los resultados. No cambies las expectativas para obtener verde.
5. Prueba el recorrido completo en escritorio y móvil. Nunca publiques la base de contactos ni expongas el servidor local.
