# Arquitectura de VulnStore

Aplicación Flask modular:

- `app/routes`: endpoints y vistas.
- `app/models.py`: entidades SQLAlchemy.
- `app/templates`: interfaz Jinja.
- `app/static`: estilos.
- `tests`: pruebas automatizadas.
- `docs`: documentación y escenarios de evaluación.

La versión inicial constituye una línea base funcional. Los PR de evaluación introducen cambios aislados para que el sistema de revisión pueda analizar el diff y compararlo con un resultado esperado.
