# ADR-001: Adopción de Plataforma PaaS y GitHub Actions para Despliegue Continuo (CD) en Producción

* **Estado:** Aprobado
* **Fecha:** 2026-11-12
* **Autores:** Célula de Desarrollo AgroValle Connect — Shalom Sofia Vargas Muñoz, Yeison Andres Cifuentes Reina, Jadith Milena Saenz Magallanes y Kevin Andres Balanta Mezu
* **Contexto Técnico:** Asignatura Ingeniería de Software II — UNIAJC

## Contexto y Problemática

El proyecto integrador AgroValle Connect requiere transicionar de la ejecución local en máquinas de desarrollo hacia un ambiente de Producción ejecutable en la nube. Se necesita una solución automatizable, integrada con el pipeline de GitHub Actions, que permita publicar incrementos funcionales de manera continua sin incurrir en costos de infraestructura ni en administración manual de servidores.

El proyecto ya cuenta con Integración Continua (CI): `./mvnw clean verify` ejecuta Checkstyle, las pruebas JUnit 5 y el umbral de cobertura de JaCoCo (≥ 60 %). El siguiente paso es que una integración verificada en `main` llegue automáticamente a un ambiente de Producción con PostgreSQL gestionado.

## Opciones Consideradas

1. **Despliegue Manual en Servidor VPS:** Ofrece control completo del sistema operativo, pero exige configuraciones manuales complejas, gestión de parches de seguridad y scripts de despliegue propensos al error humano.
2. **Despliegue Automatizado en Plataforma PaaS (Render + Neon):** Permite integración mediante Webhooks de despliegue, aprovisionamiento gestionado de PostgreSQL y ejecución transparente del contenedor Spring Boot en Java 17. La capa gratuita es suficiente para un ambiente de Producción académico.
3. **Plataforma PaaS alternativa (Railway):** Cumple los mismos objetivos, pero el disparo de despliegue requiere tokens o CLI adicionales. Se descarta para mantener el pipeline simple y basado en un único Webhook.

## Decisión Adoptada

Se aprueba la **Opción 2: Render como PaaS, Neon como PostgreSQL gestionado y GitHub Actions como orquestador de CD**.

Cada integración validada en la rama `main` disparará automáticamente el pipeline `.github/workflows/cd.yml`, el cual:

1. Ejecuta los quality gates de CI (`./mvnw clean verify`).
2. Solo si el job anterior pasa, invoca el Webhook de despliegue de Render (`DEPLOY_HOOK_URL`).
3. Ejecuta un smoke test contra `GET /api/v1/estado` y exige `"estado":"OK"` y `"entorno":"produccion"`.

La aplicación se ejecuta con el perfil `production` (`application-production.yml`), que extrae la cadena JDBC y las credenciales desde variables de entorno. El perfil `staging` (`application-staging.yml`) se conserva como alias compatible: también reporta `entorno: produccion`, de modo que un servicio que aún no haya cambiado `SPRING_PROFILES_ACTIVE` no rompe el smoke test. Por compatibilidad con el código existente se usa el prefijo `app.jwt.*` (clase `JwtProperties`) en lugar de `security.jwt.*`; el valor del secreto se inyecta desde `JWT_SECRET_KEY`.

### Configuración de secretos

Los secretos viven en GitHub Actions y se duplican como variables de entorno en Render, porque GitHub Secrets solo están disponibles durante la ejecución del workflow:

| Secreto | Uso |
| --- | --- |
| `PRODUCTION_DB_URL` | Cadena JDBC de Neon con `sslmode=require`. Respaldo: `STAGING_DB_URL`. |
| `PRODUCTION_DB_USER` | Rol de PostgreSQL de Producción. Respaldo: `STAGING_DB_USER`. |
| `PRODUCTION_DB_PASSWORD` | Contraseña del rol de Producción. Respaldo: `STAGING_DB_PASSWORD`. |
| `JWT_SECRET_KEY` | Clave HS256 de al menos 32 caracteres. |
| `DEPLOY_HOOK_URL` | Webhook de despliegue de Render. |

En Render se configuran además `SPRING_PROFILES_ACTIVE=production` y, opcionalmente, `APP_SEED_DEMO_DATA=true` para una demostración con datos de ejemplo. Las variables `STAGING_*` siguen funcionando como respaldo durante la transición.

### Estructura de la base de datos

El esquema de Producción se versiona con **Flyway** en `src/main/resources/db/migration`. Al arrancar, Flyway aplica las migraciones pendientes y Hibernate solo valida que las entidades coincidan (`ddl-auto=validate`). En una base creada antes de adoptar Flyway, `baseline-on-migrate` registra la versión 1 sin volver a ejecutar el esquema existente. La fuente de verdad del modelo es la migración versionada, no un script manual en la consola de Neon.

## Consecuencias y Mantenibilidad

### Consecuencias Positivas

* Automatización completa del ciclo de entrega (*Continuous Deployment*).
* Seguridad garantizada al inyectar contraseñas y llaves JWT desde GitHub Secrets y variables de entorno, sin credenciales en el repositorio.
* Disponibilidad de una URL pública para validación del Product Owner y pruebas de integración.
* Separación de responsabilidades: GitHub Actions verifica la calidad y Render ejecuta el artefacto.
* El smoke test verifica el entorno y la versión desplegada, no solo la disponibilidad del servicio.
* Bajo costo: capa gratuita de Render y Neon.

### Consecuencias Negativas / Limitaciones

* La capa gratuita de Render puede experimentar un tiempo de latencia inicial (*Cold Start*) de aproximadamente 30 a 60 segundos tras periodos prolongados de inactividad.
* Las credenciales deben mantenerse sincronizadas en dos paneles (GitHub Secrets y Render Environment Variables); una rotación exige actualizar ambos.
* El Webhook de Render no devuelve el resultado del build; el smoke test contra `/api/v1/estado` es la verificación efectiva del despliegue.
* El pipeline tolera los nombres históricos `STAGING_*` para no interrumpir el servicio, pero la configuración recomendada es `PRODUCTION_*`.

## Cumplimiento y Trazabilidad

* **ISO/IEC 25010 — Mantenibilidad:** la configuración por perfiles elimina valores fijos del código y permite cambiar de entorno sin recompilar.
* **ISO/IEC 25010 — Seguridad:** las credenciales no se versionan; se inyectan en tiempo de ejecución.
* **DoD del laboratorio:** perfil `application-production.yml`, secretos obligatorios, pipeline `cd.yml`, ADR y evidencia en `sprints/sprint-3/sprint-3-review.md`.

## Referencias

* Documento del laboratorio: *Despliegue Continuo (CD), GitHub Secrets y Arquitectura Evolutiva (ADRs)* — UNIAJC, Sesión 12.
* Plantilla de ADR de Michael Nygard.
* Render Deploy Hooks: <https://render.com/docs/deploy-hooks>
* Neon connection strings: <https://neon.tech/docs/connect/connect-from-any-app>
