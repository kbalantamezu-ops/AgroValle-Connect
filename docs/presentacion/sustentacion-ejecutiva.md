# AgroValle Connect — Sustentación Ejecutiva

**Formato:** 13 diapositivas + anexos  
**Duración objetivo:** 12–14 minutos  
**Audiencia:** jurado académico, Product Owner y dirección ejecutiva  
**Fecha de corte de métricas:** 3 de diciembre de 2026  
**URL de Producción:** https://agrovalle-connect-mrv2.onrender.com

> **Cómo usar este documento:** cada diapositiva trae el contenido que va en pantalla, el visual sugerido y el guion para decir en voz alta. Las métricas fueron verificadas con `./mvnw clean verify` y con los runs de GitHub Actions; no se presentan cifras ágiles sin respaldo del tablero.

---

## Diapositiva 1 — Portada

### En pantalla

# AgroValle Connect
### Del campo vallecaucano al mercado urbano, sin intermediarios innecesarios

**Sustentación ejecutiva — Ingeniería de Software II**

- Shalom Sofia Vargas Muñoz
- Yeison Andres Cifuentes Reina
- Jadith Milena Saenz Magallanes
- Kevin Andres Balanta Mezu

**Producción:** https://agrovalle-connect-mrv2.onrender.com  
**Diciembre de 2026**

### Visual sugerido

Imagen de fondo: cultivo del Valle del Cauca con un degradado verde oscuro. En la esquina inferior derecha, una captura pequeña del catálogo web.

### Guion (30 segundos)

> Buenos días. Somos el equipo de AgroValle Connect, una plataforma web que conecta directamente a los productores agrícolas del Valle del Cauca con los compradores de Cali y su área metropolitana. Hoy les vamos a mostrar qué problema resolvemos, cómo está construida la solución, qué patrones de diseño aplicamos, cómo la desplegamos de forma automática y qué métricas respaldan su calidad.

---

## Diapositiva 2 — Resumen ejecutivo

### En pantalla

## Una plataforma funcional, trazable y en producción

| Dimensión | Resultado |
| --- | --- |
| Producto | Marketplace agrícola con 5 módulos y 15 historias de usuario |
| Usuarios | Productor, comprador y administrador |
| Tecnología | Java 17 · Spring Boot 3.5.16 · PostgreSQL · Flyway |
| Calidad | 103 pruebas automatizadas · 93,14 % de cobertura de instrucciones |
| Entrega | CI en 0,8 min · commit a producción verificado en 4,0 min |
| Operación | `200 OK` en Producción con PostgreSQL conectado |

**Mensaje clave:** no entregamos un prototipo: entregamos un producto desplegado, medido y automatizado.

### Visual sugerido

Seis tarjetas KPI en dos filas, con iconos simples. Resaltar en verde las tres cifras principales: **103 pruebas**, **93,14 %**, **4,0 min**.

### Guion (1 minuto)

> En una sola diapositiva: AgroValle Connect es un marketplace agrícola con cinco módulos y quince historias de usuario. Está construido sobre Java 17 y Spring Boot 3.5.16, con PostgreSQL versionado por Flyway. La calidad no es una promesa: son 103 pruebas automatizadas, cero fallos y 93,14 % de cobertura de instrucciones. Y la entrega tampoco es manual: cada cambio en `main` pasa por integración continua y llega a producción con un smoke test que verifica el entorno y la versión. Hoy el servicio responde 200 OK con PostgreSQL conectado.

---

## Diapositiva 3 — Visión y problema

### En pantalla

## El problema: la cadena se rompe entre la finca y la mesa

- **Intermediación excesiva:** el productor recibe menos y el comprador paga más.
- **Poca visibilidad:** no se sabe en tiempo real qué se está cosechando ni dónde.
- **Logística sin trazabilidad:** el despacho no tiene seguimiento ni acuerdos claros.
- **Confianza frágil:** el comprador no conoce el origen ni el estado del pedido.

### Nuestra visión

> Convertir la oferta dispersa del Valle del Cauca en una cadena directa, justa y trazable entre productor y comprador.

**Mensaje clave:** el problema no es la falta de producto; es la falta de conexión confiable.

### Visual sugerido

Diagrama de dos cadenas:

```text
Cadena tradicional:  Productor → Intermediario 1 → Intermediario 2 → Plaza → Comprador
Cadena AgroValle:    Productor → AgroValle Connect → Comprador
```

Usar rojo para la cadena tradicional y verde para la propuesta.

### Guion (1 minuto)

> El Valle del Cauca es una despensa agrícola. Tenemos municipios con alta vocación como Dagua, Palmira, Buga, Tuluá, Caicedonia y Jamundí. Pero la cadena tradicional tiene un problema estructural: demasiados intermediarios, poca visibilidad de la cosecha y ninguna trazabilidad del despacho. El productor recibe menos, el comprador paga más y ambos pierden confianza. Nuestra visión es simple: conectar directamente la oferta de la finca con la demanda urbana, con precio justo y trazabilidad.

---

## Diapositiva 4 — Propuesta de valor y alcance

### En pantalla

## Cinco módulos que cubren el ciclo completo

| Módulo | Qué resuelve |
| --- | --- |
| Productores y ofertas | Registro de fincas y publicación de cosechas |
| Catálogo y búsqueda | Filtros por municipio, categoría y disponibilidad |
| Pedidos y stock | Carrito, orden de compra y descuento automático de inventario |
| Logística y trazabilidad | Flete por zona y seguimiento del estado del pedido |
| Panel del agricultor | Publicaciones, pedidos recibidos y ventas acumuladas |

**Cobertura:** 15 HUs priorizadas con MoSCoW · 5 páginas web · 3 roles · 28 mapeos REST

**Mensaje clave:** el comprador puede descubrir, cotizar, pedir y seguir; el productor puede publicar, vender y gestionar.

### Visual sugerido

Mapa de módulos alrededor de un círculo central “AgroValle Connect”, con el rol principal de cada módulo.

### Guion (1 minuto)

> La solución cubre el ciclo completo. El productor registra su finca y publica su cosecha. El comprador busca por municipio, categoría y disponibilidad. Puede contactar al productor, agregar al carrito, generar un pedido y ver el costo del flete según la zona. El sistema descuenta el stock, registra el pago simulado, genera notificaciones y permite seguir el estado del pedido. El agricultor tiene un panel con sus publicaciones, pedidos y ventas. Son quince historias de usuario priorizadas con MoSCoW, cinco páginas web y tres roles.

---

## Diapositiva 5 — Arquitectura MVC en 4 capas

### En pantalla

## Separación de responsabilidades, no un monolito sin orden

```mermaid
flowchart TD
    V["1. Vista<br/>HTML/JS · Postman · cliente HTTP"] -->|"HTTPS + JSON"| C["2. Controlador<br/>@RestController · DTO · @Valid"]
    C --> S["3. Servicio<br/>@Service · reglas de negocio · @Transactional"]
    S --> R["4. Modelo y persistencia<br/>@Repository · @Entity"]
    R --> DB[("PostgreSQL<br/>Flyway")]
    SEC["Spring Security · JWT"] -.-> C
    EX["GlobalExceptionHandler"] -.-> C
```

| Capa | Responsabilidad | Evidencia |
| --- | --- | --- |
| Vista | Mostrar y capturar acciones | 5 páginas HTML/JS |
| Controlador | Recibir, validar, delegar y responder HTTP | 11 `@RestController` |
| Servicio | Reglas de negocio y transacciones | 11 `@Service` |
| Modelo/persistencia | Entidades y acceso a datos | 10 `@Entity` · 8 repositorios |

**Regla de oro:** cada capa solo conoce a la inmediatamente inferior. El controlador nunca accede al repositorio y las entidades no se exponen en la API.

### Visual sugerido

El diagrama Mermaid anterior, con la columna de seguridad y manejo de errores como preocupaciones transversales.

### Guion (1 minuto 30 segundos)

> La arquitectura es una adaptación de MVC para una API REST, en cuatro capas. La vista es el cliente: las páginas HTML y JavaScript o cualquier cliente HTTP. El controlador recibe la petición, valida el DTO y delega; no tiene lógica de negocio. El servicio concentra las reglas y las transacciones. Y la capa de modelo y persistencia tiene las entidades JPA y los repositorios. Hay una regla estricta: cada capa solo conoce a la siguiente. Eso nos permite probar la lógica sin levantar la base, cambiar la interfaz sin tocar el dominio y evitar que un controlador se convierta en un “todo en uno”.

---

## Diapositiva 6 — Recorrido de una petición real

### En pantalla

## `POST /api/v1/pedidos`: una transacción, varias reglas

```mermaid
sequenceDiagram
    autonumber
    actor U as Comprador
    participant C as PedidoController
    participant S as PedidoService
    participant F as FleteService
    participant PR as ProductoRepository
    participant PD as PedidoRepository
    participant DB as PostgreSQL

    U->>C: POST /api/v1/pedidos
    C->>C: @Valid + JWT
    C->>S: crear(request, principal)
    S->>PR: findById(producto)
    PR->>DB: SELECT
    S->>S: validar stock y calcular subtotal
    S->>F: calcular flete (Strategy)
    S->>PR: descontar stock
    S->>PD: save(pedido)
    PD->>DB: INSERT
    S-->>C: PedidoResponse
    C-->>U: 201 Created
```

- **Controlador:** valida el cuerpo y extrae el usuario del JWT.
- **Servicio:** verifica medio de pago, stock, subtotal, flete, pago y notificación.
- **Repositorios:** consultan productos, guardan el pedido y la notificación.
- **Modelo:** `Pedido`, `ItemPedido`, `Pago`, `Notificacion`.
- **Transacción:** si algo falla, no queda un pedido a medias.

**Mensaje clave:** la complejidad vive en el servicio; el controlador queda delgado y la transacción es atómica.

### Visual sugerido

Diagrama de secuencia simplificado. Resaltar en verde la llamada a `FleteService` como punto donde entra el patrón Strategy.

### Guion (1 minuto)

> Veamos una petición real. El comprador envía un pedido. El controlador valida el JSON y extrae el usuario del token. El servicio verifica el medio de pago, recorre los productos, valida stock, calcula subtotales y llama al servicio de fletes, que aplica la estrategia de la zona. Luego descuenta stock, registra el pago, guarda el pedido y crea la notificación. Todo ocurre en una transacción: si falla cualquier paso, no queda un pedido inconsistente. Esa es la diferencia entre “tener endpoints” y “tener un producto confiable”.

---

## Diapositiva 7 — Patrones GoF aplicados

### En pantalla

## Patrones donde aportan valor real

| Patrón | Categoría | Dónde se aplica | Beneficio |
| --- | --- | --- | --- |
| **Strategy** | Comportamiento | `EstrategiaFlete` + 3 estrategias de zona | Agregar una zona no modifica `FleteService` |
| **Builder** | Creacional | `Usuario.builder()` y `Categoria.builder()` con Lombok | Construcción legible y segura |
| **Singleton** | Creacional | Beans de Spring (`@Service`, `@Repository`, `@RestController`) | Una instancia por componente, inyección por constructor |
| **Facade** | Estructural | Capa de servicio, por ejemplo `PedidoService` | El controlador usa una interfaz simple; el servicio coordina subsistemas |

### Strategy en fletes (HU-07)

```mermaid
classDiagram
    class EstrategiaFlete {
      <<interface>>
      +zona() String
      +aplicaA(municipio) boolean
      +calcular(pesoKg) BigDecimal
    }
    class TarifaFleteBase {
      <<abstract>>
    }
    class FleteZonaCercanaStrategy
    class FleteZonaIntermediaStrategy
    class FleteZonaLejanaStrategy
    class FleteService {
      -List~EstrategiaFlete~ estrategias
      +calcular(request) FleteResponse
    }

    EstrategiaFlete <|.. TarifaFleteBase
    TarifaFleteBase <|-- FleteZonaCercanaStrategy
    TarifaFleteBase <|-- FleteZonaIntermediaStrategy
    TarifaFleteBase <|-- FleteZonaLejanaStrategy
    FleteService --> EstrategiaFlete
```

**Transparencia:** las notificaciones hoy se persisten directamente en el servicio. Un patrón Observer con eventos queda como evolución, no como algo que ya esté implementado.

### Visual sugerido

Diagrama de clases de Strategy + tabla de patrones. Mantener la tabla visible y el diagrama a la derecha si el formato lo permite.

### Guion (1 minuto 30 segundos)

> No aplicamos patrones por moda; los aplicamos donde resuelven un problema. El más visible es Strategy en fletes. Tenemos una interfaz `EstrategiaFlete` y tres implementaciones: zona cercana, intermedia y lejana. `FleteService` recibe la lista de estrategias y elige la primera que aplica al municipio. Si mañana agregamos un municipio nuevo, creamos una clase nueva y no tocamos el servicio: eso es abierto/cerrado. También usamos Builder de Lombok para construir entidades legibles, Singleton a través de los beans de Spring y Facade en la capa de servicio, donde `PedidoService` coordina repositorios, fletes, pagos y notificaciones. Lo que no hicimos fue forzar Observer: las notificaciones hoy se guardan directamente; el evento queda como siguiente evolución.

---

## Diapositiva 8 — Seguridad y datos

### En pantalla

## Seguridad y consistencia desde el diseño

### Seguridad

- **JWT HS256 stateless** con Spring Security.
- **BCrypt** para contraseñas; nunca se almacenan en texto plano.
- **Roles:** `ADMIN`, `AGRICULTOR`, `COMPRADOR`.
- **Autorización por propiedad:** un agricultor solo edita sus productos y pedidos.
- **DTOs:** las entidades no se exponen; `password_hash` no sale de la API.
- **Validación** con Jakarta Validation y errores JSON uniformes.

### Datos

- **PostgreSQL** en Producción, **H2** en desarrollo y pruebas.
- **Flyway** versiona el esquema (`V1__schema_inicial.sql`).
- `ddl-auto=validate`: Hibernate valida, no improvisa tablas.
- `baseline-on-migrate` para bases existentes.
- Credenciales por variables de entorno, nunca en el repositorio.

**Mensaje clave:** la seguridad y la integridad no son un módulo aparte; son propiedades de toda la arquitectura.

### Visual sugerido

Flujo horizontal: `Login → JWT → JwtAuthenticationFilter → Autorización por rol/propiedad → Recurso`. Debajo, una línea de tiempo de Flyway: `V1 → validate → producción`.

### Guion (1 minuto)

> En seguridad usamos JWT HS256 con sesiones stateless, BCrypt para contraseñas y tres roles. La autorización no es solo por rol: también validamos propiedad. Un agricultor no puede editar el producto de otro. Los DTOs evitan exponer entidades y datos sensibles. En datos, PostgreSQL es la fuente de verdad, Flyway versiona el esquema y Hibernate solo valida. Eso evita el clásico `ddl-auto=update` que cambia tablas sin control. Las credenciales viven en variables de entorno, no en el repositorio.

---

## Diapositiva 9 — CI/CD

### En pantalla

## De un push a Producción, con evidencia

```mermaid
flowchart LR
    A["Push / PR<br/>main · develop"] --> B["CI<br/>Checkstyle · 103 tests · JaCoCo ≥ 60 %"]
    B -->|"main + gates OK"| C["CD<br/>validar secretos"]
    C --> D["Deploy hook<br/>Render"]
    D --> E["Smoke test<br/>GET /api/v1/estado"]
    E -->|"estado OK + entorno produccion"| F["Producción<br/>Render + Neon PostgreSQL"]
    E -->|"falla"| X["Pipeline falla<br/>no se declara éxito"]
```

### Evidencia

| Etapa | Resultado |
| --- | --- |
| CI | **0,8 min** · Checkstyle + 103 pruebas + JaCoCo |
| CD | **4,0 min** · quality gates + deploy + smoke test |
| Producción | `200 OK` · `perfil: production` · `entorno: produccion` · `version: 3.0.0-final` |
| Base de datos | PostgreSQL conectado |

**Mensaje clave:** cada cambio en `main` llega a Producción con calidad verificada y una prueba real de que el build desplegado responde.

### Visual sugerido

Pipeline horizontal con tres puertas: **calidad**, **despliegue**, **smoke test**. Marcar en verde la última.

### Guion (1 minuto 15 segundos)

> El pipeline tiene dos workflows. CI se ejecuta en push y pull request a `main` y `develop`: Checkstyle, compilación, 103 pruebas y el umbral de cobertura de JaCoCo. CD se ejecuta en `main`: primero repite los quality gates, luego valida que existan los secretos, dispara el deploy hook de Render y hace un smoke test contra `/api/v1/estado`. Ese smoke test no se conforma con un 200: exige `estado OK` y `entorno produccion`. Así sabemos que no estamos viendo una versión vieja. En el último run funcional, CI tardó 0,8 minutos y el commit a producción verificado tardó 4,0 minutos.

---

## Diapositiva 10 — Métricas verificables

### En pantalla

## La calidad se mide; no se declara

| Dimensión | Métrica | Resultado |
| --- | --- | --- |
| Pruebas | Casos automatizados | **103** |
| Pruebas | Fallos / errores / omitidas | **0 / 0 / 0** |
| Cobertura | Instrucciones | **93,14 %** (3.829 / 4.111) |
| Cobertura | Ramas | **69,17 %** (83 / 120) |
| Cobertura | Líneas | **93,30 %** (808 / 866) |
| Estilo | Checkstyle | **0 violaciones** |
| Escala | Archivos Java de producción | **87** (~2.900 líneas) |
| API | Mapeos REST / controladores | **28 / 11** |
| Datos | Entidades / repositorios | **10 / 8** |
| CI | Duración | **0,8 min** |
| CD | Commit → Producción verificado | **4,0 min** |
| Operación | Health check | **200 OK · PostgreSQL Connected** |

**Corte:** 3 de diciembre de 2026 · `./mvnw clean verify` en verde · run CD `46500206109`.

> **Nota de transparencia:** no se presentan Velocity, CFD ni Lead Time porque el historial del tablero no está exportado. No inventamos esas cifras; las métricas de ingeniería sí están verificadas.

### Visual sugerido

Tabla con semáforos verdes. Destacar tres números grandes: **103**, **93,14 %**, **4,0 min**. Dejar la nota de transparencia en letra pequeña al pie.

### Guion (1 minuto 15 segundos)

> Estas son las métricas del corte. Ciento tres pruebas, cero fallos. Cobertura de 93,14 % de instrucciones, 69,17 % de ramas y 93,30 % de líneas, muy por encima del mínimo de 60 %. Cero violaciones de Checkstyle. La API tiene 28 mapeos REST sobre 11 controladores, 10 entidades y 8 repositorios. El pipeline de CI tarda 0,8 minutos y el commit a producción verificado tarda 4 minutos. Hoy producción responde 200 con PostgreSQL conectado. Lo que no voy a hacer es inventar Velocity o Lead Time: esas métricas requieren el historial del tablero y no está exportado. Prefiero mostrar lo que sí puedo demostrar.

---

## Diapositiva 11 — Riesgos y mitigaciones

### En pantalla

## Conocemos los límites y tenemos ruta

| Riesgo | Impacto | Mitigación |
| --- | --- | --- |
| Cold start de Render (30–60 s) | Primera visita lenta | Monitoreo, warm-up y plan pago si se exige SLA |
| Secretos en GitHub y Render | Rotación manual | Procedimiento documentado y mínimo privilegio |
| Sin rollback automático | Volver atrás toma tiempo | Redeploy del tag anterior; evolucionar a blue-green |
| Concurrencia de stock | Sobrevender en picos | Transacción actual; siguiente: bloqueo optimista |
| Observabilidad limitada | Diagnóstico lento | Health check hoy; siguiente: Actuator, métricas y alertas |
| Pago simulado | No cobra de verdad | Integrar pasarela real en la siguiente iteración |

**Mensaje clave:** un producto serio no oculta sus límites; los prioriza y los convierte en roadmap.

### Visual sugerido

Matriz impacto × probabilidad con seis riesgos. Usar tarjetas de color: verde (controlado), ámbar (vigilado), rojo (prioritario).

### Guion (1 minuto)

> También sabemos qué nos falta. Render en capa gratuita tiene cold start; si el SLA importa, hay que pasar a un plan pago o hacer warm-up. Los secretos están en dos paneles, GitHub y Render, y requieren un procedimiento de rotación. No tenemos rollback automático: hoy se resuelve redesplegando el tag anterior; el siguiente paso es blue-green. La concurrencia de stock está cubierta por transacción, pero el siguiente paso es bloqueo optimista. La observabilidad se limita al health check; el roadmap incluye Actuator y alertas. Y el pago es simulado: la pasarela real es una integración pendiente. Presentar los límites también es parte de hacer ingeniería seria.

---

## Diapositiva 12 — Roadmap

### En pantalla

## De producto académico a plataforma escalable

### Corto plazo (1–2 iteraciones)

- Bloqueo optimista y pruebas de concurrencia de stock.
- Paginación de catálogo y pedidos.
- Actuator, métricas y alertas.
- Testcontainers para pruebas de integración con PostgreSQL.

### Mediano plazo

- Pasarela de pagos real.
- Refresh tokens y permisos más granulares.
- Notificaciones por eventos (Observer / `ApplicationEventPublisher`).
- Panel de analítica para el productor.

### Largo plazo

- Expansión a otras regionales.
- SLA y plan de continuidad.
- Analítica de demanda y precios para decisiones de siembra.

**Mensaje clave:** la base está lista para crecer sin reescribir el núcleo.

### Visual sugerido

Línea de tiempo de tres horizontes con 3–4 tarjetas cada uno.

### Guion (45 segundos)

> El roadmap tiene tres horizontes. En el corto plazo, fortalecer concurrencia, paginación, observabilidad y pruebas de integración con Testcontainers. En el mediano, pasarela de pagos real, refresh tokens, notificaciones por eventos y analítica para el productor. En el largo, expansión regional, SLA y analítica de demanda. La arquitectura por capas y el pipeline ya permiten crecer sin reescribir el núcleo.

---

## Diapositiva 13 — Cierre

### En pantalla

## Tres ideas para llevarse

1. **Visión:** comercio directo, justo y trazable entre el campo y la ciudad.
2. **Arquitectura:** MVC en 4 capas, patrones aplicados con criterio y seguridad desde el diseño.
3. **Entrega:** CI/CD automatizado, métricas verificables y producción funcionando.

### Demo en vivo (2 minutos)

1. Catálogo y búsqueda por municipio/categoría.
2. Pedido con flete calculado por zona.
3. Panel del agricultor y cambio de estado.
4. `GET /api/v1/estado` → `200 OK`, `perfil: production`, `entorno: produccion`, `version: 3.0.0-final`.

**Producción:** https://agrovalle-connect-mrv2.onrender.com  
**Salud:** https://agrovalle-connect-mrv2.onrender.com/api/v1/estado

**Gracias. ¿Preguntas?**

### Visual sugerido

Tres columnas con los íconos de visión, arquitectura y entrega. Al pie, un código QR a la URL de Producción.

### Guion (45 segundos)

> Para cerrar, tres ideas. Primero, una visión clara: comercio directo, justo y trazable. Segundo, una arquitectura que no es solo académica: cuatro capas, patrones aplicados con criterio y seguridad desde el diseño. Tercero, una entrega real: CI/CD, métricas verificables y producción funcionando. Ahora hacemos una demo corta y quedamos atentos a sus preguntas.

---

## Anexo A — Evidencias y enlaces

| Evidencia | Enlace |
| --- | --- |
| Repositorio | https://github.com/kbalantamezu-ops/AgroValle-Connect |
| Producción | https://agrovalle-connect-mrv2.onrender.com |
| Health check | https://agrovalle-connect-mrv2.onrender.com/api/v1/estado |
| CI (run funcional) | https://github.com/kbalantamezu-ops/AgroValle-Connect/actions/runs/46500206001 |
| CD (run funcional) | https://github.com/kbalantamezu-ops/AgroValle-Connect/actions/runs/46500206109 |
| Tag final | `v3.0.0-final` |
| ADR de despliegue | `docs/architecture-decisions/ADR-001-despliegue-produccion-paas.md` |
| Diagramas UML | `docs/architecture/diagramas-uml.md` |
| Métricas | `docs/metrics/sprint-metrics-corte3.md` |

### Comandos de verificación

```bash
# Calidad completa: Checkstyle + pruebas + JaCoCo
./mvnw clean verify

# Salud de Producción
curl -i https://agrovalle-connect-mrv2.onrender.com/api/v1/estado
```

---

## Anexo B — Preguntas esperadas y respuestas

### ¿Por qué Spring Boot y no Node, Django o Flask?

Porque el proyecto exige Java y Spring Boot, y además ofrece un ecosistema maduro para seguridad (Spring Security), persistencia (Spring Data JPA), validación y pruebas. Java 17 es LTS y el equipo ya tenía la base académica. La decisión prioriza mantenibilidad y soporte a largo plazo.

### ¿Por qué MVC en 4 capas y no una arquitectura hexagonal?

MVC en 4 capas es suficiente para el tamaño y el equipo del proyecto. Separar controlador, servicio, repositorio y modelo ya elimina el acoplamiento crítico y permite probar la lógica sin la base. Una arquitectura hexagonal sería una evolución si aparecen múltiples adaptadores (por ejemplo, una app móvil o una pasarela de pagos real).

### ¿Cómo garantizan que el código no se degrade?

Con tres barreras: Checkstyle en cada push, 103 pruebas automatizadas y un umbral de cobertura de JaCoCo del 60 %. Hoy estamos en 93,14 % de instrucciones. Además, el CD no despliega si falla cualquier quality gate.

### ¿Qué pasa si Render se cae?

El health check `/api/v1/estado` permite detectarlo. La aplicación es stateless, así que puede redesplegarse o escalarse horizontalmente. Hoy no hay rollback automático; el tag `v3.0.0-final` permite volver a una versión conocida. El siguiente paso es blue-green con rollback automatizado.

### ¿Cómo escalan la base de datos?

PostgreSQL con índices y consultas filtradas; el siguiente paso es paginación y bloqueo optimista para stock. Flyway permite evolucionar el esquema de forma controlada. Para picos de lectura se puede agregar caché o réplicas de lectura.

### ¿Cómo protegen los datos personales?

JWT con expiración, BCrypt para contraseñas, DTOs para no exponer entidades, autorización por rol y propiedad, y secretos fuera del repositorio. Falta una política formal de retención y auditoría, que está en el roadmap.

### ¿Por qué no presentan Velocity o Lead Time?

Porque el historial del tablero no está exportado y no queremos inventar cifras. Las métricas de ingeniería y operación sí están verificadas con el build y los runs de GitHub Actions. En cuanto el tablero esté exportado, se pueden calcular Velocity, CFD y Lead/Cycle Time con datos reales.

---

## Anexo C — Versión corta de 5 minutos

### Pitch de 60 segundos

> AgroValle Connect conecta directamente a los productores del Valle del Cauca con los compradores de Cali. En una sola plataforma pueden publicar cosechas, buscar por municipio, pedir con flete calculado y seguir el estado del despacho. Está construida sobre Java 17 y Spring Boot, con arquitectura MVC en cuatro capas, patrones Strategy y Builder, seguridad JWT y PostgreSQL versionado con Flyway. Cada cambio pasa por 103 pruebas, 93,14 % de cobertura y un pipeline que lo despliega a Producción en cuatro minutos con smoke test. Hoy está en vivo y responde 200 OK. Eso es AgroValle Connect: comercio directo, arquitectura mantenible y entrega automatizada.

Si el tiempo se reduce, usar estas diapositivas y este orden:

1. **Portada** (15 s)
2. **Resumen ejecutivo** (45 s)
3. **Visión y problema** (45 s)
4. **Arquitectura MVC 4 capas** (60 s)
5. **Patrones GoF** (60 s)
6. **CI/CD** (45 s)
7. **Métricas** (45 s)
8. **Cierre y demo** (45 s)

**Frase de cierre:** “AgroValle Connect no es solo un CRUD: es una cadena comercial directa, con arquitectura mantenible, entrega automatizada y métricas que se pueden verificar.”

---

## Anexo D — Cómo llevar esto a PowerPoint

1. Crea 13 diapositivas en blanco con una plantilla sobria (verde oscuro, blanco y un acento ámbar).
2. Copia el bloque **“En pantalla”** de cada diapositiva; no copies el guion en la diapositiva.
3. Pega el **“Guion”** en las notas del presentador de PowerPoint.
4. Para los diagramas Mermaid:
   - Copia el bloque ```mermaid``` en <https://mermaid.live>.
   - Exporta como PNG o SVG.
   - Insértalo en la diapositiva correspondiente.
5. Respeta una idea por diapositiva y máximo 6 líneas de texto.
6. Usa la tabla de métricas como diapositiva de evidencia, no como diapositiva de lectura.
7. Ensaya con cronómetro: 12–14 minutos es el objetivo; la versión corta está en el Anexo C.

---

## Anexo E — Checklist antes de presentar

- [ ] Abrir la URL de Producción y verificar `200 OK`.
- [ ] Tener a mano la respuesta de `/api/v1/estado` con `perfil: production` y `entorno: produccion`.
- [ ] Probar el flujo de catálogo, pedido y panel del agricultor.
- [ ] Tener abierto el run de CD en GitHub Actions.
- [ ] Tener abierto el reporte JaCoCo (`target/site/jacoco/index.html`).
- [ ] Verificar que la demo no dependa de datos que puedan haberse borrado.
- [ ] Si Render está dormido, hacer un request de calentamiento 2 minutos antes.
- [ ] Tener el tag `v3.0.0-final` visible como respaldo.
