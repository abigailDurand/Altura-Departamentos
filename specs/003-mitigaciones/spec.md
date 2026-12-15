# 003 · Mitigar los dos incumplimientos de configuración

Esta especificación se deriva de [los hallazgos iniciales](../../evidence/before/findings.json) de la segunda iteración. La evaluación inicial registró valores ausentes en la portada. Son diferencias frente a la política definida, sin evidencia de acceso a dispositivos ni de explotación.

| Mitigación | Hallazgo | Objetivo y criterio de cierre |
|---|---|---|
| MIT-01 | H-S07 | Declarar deshabilitados cámara, micrófono y geolocalización del visitante. Mantener el mapa mediante coordenadas del edificio. Debe pasar S07. |
| MIT-02 | H-S08 | Declarar aislamiento de ventanas por origen. Conservar el enlace externo al mapa. Debe pasar S08. |

Se exige que los 13 criterios pasen sin alterar su lógica o expectativas. Los valores exactos proceden de la spec 002. Cada corrección se vincula a un único hallazgo en acceptance.json.
