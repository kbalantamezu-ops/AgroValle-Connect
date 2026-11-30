# Changelog

Todos los cambios relevantes del proyecto se documentan en este archivo.
El formato sigue [Keep a Changelog](https://keepachangelog.com/es-ES/1.0.0/) y
[Versionamiento Semántico](https://semver.org/lang/es/).

## [3.0.0] - 2026-11-30

### Cambiado

- Migración del backend a **Spring Boot 3.5.16** manteniendo Java 17 LTS.
- Sustitución de los starters de Spring Boot 4 por los equivalentes de Spring Boot 3 (`spring-boot-starter-web`, `spring-boot-starter-test`).
- Adaptación de imports a Jackson 2 y a `AutoConfigureMockMvc` de Spring Boot 3.
- El pipeline de CD y el servicio de Render pasan a denominarse **Producción** (`application-production.yml`, job `deploy-to-production`).
- El perfil `staging` se conserva como alias compatible y reporta `entorno: produccion`.

### Agregado

- **Flyway** como gestor del esquema PostgreSQL, con `V1__schema_inicial.sql` alineado al modelo JPA.
- Validación del esquema con `ddl-auto=validate` en los perfiles `postgres`, `staging` y `production`, y `baseline-on-migrate` para bases existentes.
- Campos `entorno` y `version` en `GET /api/v1/estado` para verificar qué build está desplegado.
- Smoke test de Producción que exige `"estado":"OK"` y `"entorno":"produccion"`.
- Variables `PRODUCTION_DB_*` y `PRODUCTION_APP_URL`, con respaldo en las históricas `STAGING_*`.
- Documentación de migraciones y enlaces actualizados a los diagramas Mermaid y al tablero de GitHub Projects.

### Corregido

- El `Dockerfile` ya no depende de un `checkstyle.xml` en la raíz del repositorio.

## [1.4.0] - 2026-11-12

### Agregado

- Perfil `staging` en `application-staging.yml` con configuración tomada de variables de entorno.
- Endpoint público de salud `GET /api/v1/estado` con verificación de la conexión a PostgreSQL.
- Pipeline de Despliegue Continuo `.github/workflows/cd.yml` que ejecuta los quality gates y dispara el deploy hook de Render.
- Script `docs/diseno/schema.sql` con el esquema completo de PostgreSQL para Staging.
- ADR `docs/architecture-decisions/ADR-001-despliegue-produccion-paas.md` (antes `ADR-001-despliegue-staging-paas.md`) y evidencia en `sprints/sprint-3/sprint-3-review.md`.
- Retrospectiva del Sprint 3 en `sprints/sprint-3/sprint-3-retrospective.md`.
- Diagramas de diseño en formato Markdown/Mermaid dentro de `docs/architecture/images/`: componentes, despliegue, secuencia, entidad-relación y arquitectura en capas.

### Seguridad

- Las credenciales de Staging se inyectan desde GitHub Secrets y variables de entorno de Render; no se versionan.
- El pipeline valida la presencia de los cinco secretos obligatorios antes de desplegar.

## [1.3.0] - 2026-11-11

### Agregado

- `PUT /api/v1/productos/{id}` para editar publicaciones conservando el agricultor propietario.
- `DELETE /api/v1/productos/{id}` con respuesta `204` cuando el producto no tiene pedidos asociados.
- Autorización por propietario o administrador para editar y eliminar productos.
- Acciones de edición y eliminación en el panel del agricultor, con formulario modal y confirmación previa.
- Manejo de errores `403` y `409` en el panel mediante notificaciones.

### Seguridad

- El borrado de un producto con ítems de pedido asociados responde `409 Conflict` para preservar la trazabilidad.

## [1.2.0] - 2026-11-11

### Agregado

- Cotización de flete en el checkout según el municipio de entrega y el peso total del pedido.
- `POST /api/v1/pedidos` acepta `municipioDestino`; la respuesta incluye `flete`, `fleteZona` y `municipioDestino`.
- El total del pedido y el monto del pago incluyen el flete.
- Reposición automática del stock cuando un pedido pasa a `CANCELADO`.
- Visualización de subtotal, flete y total en el detalle del pedido.

### Corregido

- La normalización de municipios del flete ahora ignora tildes y mayúsculas, por lo que `TULUA`/`Tuluá` y
  `JAMUNDI`/`Jamundí` se asignan a la zona correcta.

### Cambiado

- El pedido de ejemplo del perfil de desarrollo ahora incluye flete a Cali y un total consistente con sus ítems.

## [1.1.0] - 2026-11-11

### Agregado

- Autenticación stateless con JWT HS256 y roles `ADMIN`, `AGRICULTOR` y `COMPRADOR`.
- Endpoints `/api/v1/auth/login`, `/auth/me`, `/auth/registro/comprador` y `/auth/registro/agricultor`.
- Autorización por propiedad: cada comprador ve sus pedidos y cada agricultor gestiona sus productos y pedidos.
- Página `/login.html` con inicio de sesión, registro de compradores y registro de agricultores con cuenta vinculada.
- El frontend adjunta `Authorization: Bearer` y adapta catálogo, checkout, pedidos y panel según el rol.
- Cuentas demo de comprador, agricultor y administrador en el perfil de desarrollo.

### Cambiado

- El listado de pedidos se filtra por comprador, agricultor o administrador.
- Publicar productos, crear pedidos, reseñar y consultar pedidos requieren autenticación.
- `Usuario` ahora incluye `rol` y `agricultorId`, y las respuestas nunca exponen la contraseña.
- La configuración JWT se toma de `app.jwt.secret` / `APP_JWT_SECRET` (obligatoria en el perfil `postgres`).

### Seguridad

- Filtro JWT, respuestas JSON de 401/403 y `PasswordEncoder` BCrypt gestionado por Spring Security.
- Consola H2 deshabilitada en el perfil `postgres`.

### Pendiente para próximas versiones

- Migraciones de base de datos con Flyway o Liquibase.
- Integración del costo de flete en el checkout y despliegue público.
- Reposición de stock al cancelar pedidos y edición/eliminación de productos.

## [1.0.0] - 2026-11-11

### Agregado

- Catálogo web con búsqueda, filtros por municipio/categoría/disponibilidad y precios promedio.
- Carrito de compras, checkout, medios de pago y creación de pedidos con descuento de stock.
- Consulta de pedidos, línea de tiempo, notificaciones y reseñas de agricultores.
- Panel del agricultor con publicaciones, pedidos recibidos y ventas acumuladas (HU-15).
- Cálculo de fletes con patrón Strategy.
- Documentación de Sprint 2, retrospectiva y bitácora actualizada.
- Dockerfile, Docker Compose y variables de entorno de ejemplo.

### Corregido

- Marcadores de conflicto de merge en `Producto.java` y `pom.xml`.
- Configuración de Checkstyle y compilación del proyecto.
- Advertencias de estilo en `TarifaFleteBase` y `UsuarioService`.

### Cambiado

- Endpoints de fletes y usuarios versionados bajo `/api/v1`.
- CORS configurable mediante `APP_CORS_ALLOWED_ORIGINS`.
- Los datos de ejemplo se controlan con `APP_SEED_DEMO_DATA` y quedan desactivados en PostgreSQL.

### Seguridad

- Contraseñas de compradores cifradas con BCrypt.

### Pendiente para próximas versiones

- Autenticación y autorización con JWT.
- Migraciones de base de datos con Flyway o Liquibase.
- Integración del costo de flete en el checkout y despliegue público.
