# Modelos 3D

Visor público para compartir modelos por WhatsApp: una página por modelo (`<slug>/`), con el modelo en 3D para girar,
acercar y mover la luz, la foto y la vista previa (`og.jpg`) que enseña WhatsApp al pegar el enlace.

Web: https://diegofuenteslamoneda.github.io/modelos/

- Solo se publica una malla simplificada (`modelo.m3d`: gzip, posiciones cuantizadas), nunca los archivos de impresión.
- Se genera con `construir_web.py` (lista `PUBLICOS`) a partir del taller; las plantillas son `plantilla_modelo.html`
  y `plantilla_portada.html`. Después: commit y push, y GitHub Pages la publica en un minuto.
- three.js 0.160.0 desde jsDelivr.
