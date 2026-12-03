# Arquitectura MVC en 4 Capas y Patrones GoF: AgroValle Connect

Este documento explica cómo se organiza AgroValle Connect (Java 17, Spring Boot 3.5.16, PostgreSQL) en una arquitectura MVC de cuatro capas y qué patrones de diseño del catálogo GoF (Gang of Four) se aplican realmente en el código.

---

## 1. Arquitectura MVC en 4 capas

El patrón MVC separa la presentación, el control del flujo y los datos. En una aplicación Spring Boot con API REST es habitual dividir además la lógica de negocio en una capa propia, lo que da cuatro capas.

```mermaid
flowchart TD
    A["1. Vista<br/>Cliente HTTP: front web, Postman o Swagger"] -->|"JSON sobre HTTP"| B["2. Controlador<br/>@RestController + DTO + validación"]
    B --> C["3. Servicio<br/>@Service: reglas de negocio y transacciones"]
    C --> D["4. Modelo y persistencia<br/>@Repository + @Entity"]
    D -->|"JPA / JDBC"| E[("PostgreSQL<br/>versionado con Flyway")]
```

| Capa | Responsabilidad | Tecnología | Ejemplo real |
|---|---|---|---|
| **1. Vista** | Mostrar datos y recibir las acciones del usuario. En una API REST la "vista" es el cliente HTTP y el front web. | HTML5, CSS3, JavaScript vanilla, Postman | `index.html`, `login.html`, `panel.html` |
| **2. Controlador** | Recibir la petición, validar el DTO de entrada, delegar en el servicio y devolver la respuesta HTTP. No contiene lógica de negocio. | `@RestController`, DTO, Jakarta Validation | `PedidoController`, `ProductoController` |
| **3. Servicio** | Reglas de negocio: validar stock, calcular subtotales y fletes, cifrar contraseñas, coordinar repositorios y transacciones. | `@Service`, `@Transactional`, BCrypt | `PedidoService`, `ProductoService`, `FleteService` |
| **4. Modelo y persistencia** | Entidades del dominio y acceso a datos. Representa las tablas del DER. | `@Entity`, `@Repository`, Spring Data JPA, Flyway | `Pedido`, `Producto`, `PedidoRepository` |

### Reglas de dependencia

1. Cada capa solo conoce a la inmediatamente inferior: **Controlador → Servicio → Repositorio**.
2. El controlador nunca accede directamente a un repositorio.
3. Las entidades no se exponen en la API: el controlador entrega y recibe **DTO**, de modo que datos como `password_hash` no salen del sistema.
4. Las reglas de negocio viven solo en el servicio, para poder probarlas con JUnit sin levantar la base de datos.
5. La seguridad y el manejo de errores son preocupaciones transversales: `Spring Security` protege la entrada y `GlobalExceptionHandler` traduce excepciones a respuestas JSON uniformes.

### Estructura real de paquetes

El proyecto usa una organización por **módulo funcional**. Cada paquete agrupa sus propias capas:

```text
com.agrovalle.agrovalle_connect
├── agricultores/   -> AgricultorController, AgricultorService, AgricultorRepository, Agricultor
├── auth/           -> AuthController, AuthService, JwtService, JwtAuthenticationFilter
├── catalogo/       -> CatalogoController, Categoria, Municipio
├── comun/          -> GlobalExceptionHandler, EstadoController, ApiError
├── config/         -> SeguridadConfig, DataInitializer
├── fletes/         -> FleteController, FleteService, EstrategiaFlete, estrategias por zona
├── pagos/          -> MedioPagoController, MedioPago, Pago
├── pedidos/        -> PedidoController, PedidoService, Pedido, ItemPedido, Notificacion
├── productos/      -> ProductoController, ProductoService, Producto, PrecioService
├── resenas/        -> ResenaController, ResenaService, Resena
└── usuarios/       -> UsuarioController, UsuarioService, Usuario, UsuarioMapper
```

Esta organización mantiene juntas las clases que cambian por la misma razón (cohesión por funcionalidad) y conserva la separación de capas dentro de cada módulo.

---

## 2. Patrones GoF aplicados

Se seleccionaron patrones que resuelven problemas reales del producto. La siguiente tabla distingue lo que está implementado de lo que es una evolución futura.

| Patrón | Categoría GoF | Dónde se usa en AgroValle Connect | Estado |
|---|---|---|---|
| **Strategy** | Comportamiento | Cálculo de fletes por zona (HU-07) | Aplicado |
| **Builder** | Creacional | `Usuario.builder()`, `Categoria.builder()` con Lombok | Aplicado |
| **Singleton** | Creacional | Beans `@Service`, `@Repository` y `@RestController` de Spring | Aplicado (por Spring) |
| **Facade** | Estructural | Capa de servicio, por ejemplo `PedidoService` | Aplicado |
| **Observer** | Comportamiento | Notificaciones de cambio de estado (HU-14) | No implementado como GoF; evolución futura con eventos |

### 2.1 Strategy — cálculo de fletes por zona

**Intención:** definir una familia de algoritmos intercambiables y elegir uno en tiempo de ejecución.

**Aplicación real:** `EstrategiaFlete` define el contrato; `TarifaFleteBase` centraliza el cálculo común; `FleteZonaCercanaStrategy`, `FleteZonaIntermediaStrategy` y `FleteZonaLejanaStrategy` parametrizan las tarifas y los municipios. `FleteService` recibe la lista de estrategias ordenadas con `@Order` y elige la primera que aplica al municipio.

```java
public interface EstrategiaFlete {
    String zona();
    boolean aplicaA(String municipio);
    BigDecimal calcular(BigDecimal pesoKg);
}
```

```java
@Service
public class FleteService {
    private final List<EstrategiaFlete> estrategias;

    public FleteResponse calcular(FleteRequest request) {
        EstrategiaFlete estrategia = estrategias.stream()
                .filter(e -> e.aplicaA(request.municipio()))
                .findFirst()
                .orElseThrow(() -> new RecursoNoEncontradoException(
                        "No hay tarifa de flete para el municipio " + request.municipio()));
        return new FleteResponse(request.municipio(), estrategia.zona(),
                request.pesoKg(), estrategia.calcular(request.pesoKg()));
    }
}
```

**Beneficio:** agregar una zona nueva no obliga a modificar `FleteService`; se crea otra clase que implemente `EstrategiaFlete` y se marca con `@Component`. Esto respeta el principio abierto/cerrado (OCP) y elimina un `if/else` creciente.

**Evidencia en pruebas:** `FleteEstrategiasTest`, `FleteServiceTest` y `FleteControllerTest`.

### 2.2 Builder — construcción legible de entidades

**Intención:** separar la construcción de un objeto complejo de su representación, permitiendo una construcción paso a paso y legible.

**Aplicación real:** las entidades `Usuario` y `Categoria` usan `@Builder` de Lombok. Los mappers construyen objetos de forma explícita:

```java
return Usuario.builder()
        .nombre(request.nombre())
        .email(request.email().trim().toLowerCase())
        .passwordHash(passwordHash)
        .telefono(request.telefono())
        .rol(Rol.COMPRADOR)
        .build();
```

**Beneficio:** evita constructores con muchos parámetros posicionales, hace explícito qué campo se está asignando y reduce errores al crear entidades.

### 2.3 Singleton — componentes gestionados por Spring

**Intención:** garantizar que exista una única instancia de una clase y ofrecer un punto de acceso a ella.

**Aplicación real:** Spring crea por defecto una sola instancia (scope `singleton`) de cada bean. `PedidoService`, `ProductoRepository` o `PedidoController` existen una sola vez y se inyectan por constructor donde se necesitan.

**Beneficio:** ahorro de memoria y un único punto de coordinación. Los servicios no guardan estado propio de una petición, lo que evita errores de concurrencia entre usuarios.

### 2.4 Facade — la capa de servicio como fachada

**Intención:** ofrecer una interfaz simple a un conjunto de subsistemas complejos.

**Aplicación real:** `PedidoService` actúa como fachada para la creación y gestión de pedidos. El controlador llama a un único método (`crear`, `cambiarEstado`) y el servicio coordina por dentro varios subsistemas: `ProductoRepository`, `PedidoRepository`, `NotificacionRepository`, `MedioPagoRepository`, `FleteService` y `AutorizacionService`.

**Beneficio:** el controlador queda delgado, la lógica de negocio queda en un solo lugar y es más fácil de probar y de mantener.

### 2.5 Observer — evolución, no implementación actual

Las notificaciones de cambio de estado se persisten hoy directamente en `PedidoService` mediante `NotificacionRepository`. No se afirma que Observer esté implementado. La evolución natural es publicar un evento de dominio con `ApplicationEventPublisher` y escuchar con `@EventListener`, de modo que nuevos observadores (correo, SMS, analítica) se agreguen sin modificar el servicio de pedidos.

---

## 3. Otros patrones usados que no son GoF

Estos patrones también aparecen en el proyecto, pero pertenecen a otros catálogos y por eso no se cuentan entre los anteriores:

- **Repository:** `AgricultorRepository`, `ProductoRepository`, `PedidoRepository`, etc. encapsulan el acceso a datos.
- **DTO (Data Transfer Object):** objetos que transportan datos entre el controlador y el cliente sin exponer las entidades.
- **Mapper:** `UsuarioMapper`, `AgricultorMapper` y `ProductoMapper` convierten entre entidad y DTO.
- **Inyección de dependencias (IoC):** Spring entrega a cada clase los componentes que necesita por constructor.

---

## 4. Relación con la calidad (ISO/IEC 25010)

| Decisión de arquitectura | Atributo de calidad |
|---|---|
| Separación en capas y reglas de dependencia | Mantenibilidad |
| Lógica de negocio solo en servicios | Facilidad de prueba y fiabilidad |
| DTO en lugar de entidades en la API | Seguridad |
| Strategy para fletes | Modificabilidad y extensibilidad |
| Flyway + `ddl-auto=validate` | Fiabilidad y consistencia de datos |
| JWT, BCrypt y autorización por propiedad | Seguridad |
| CI/CD con quality gates y smoke test | Desplegabilidad y confiabilidad operativa |

---

## 5. Trazabilidad de la calidad

- **Pruebas:** 103 casos automatizados, 0 fallos, 0 errores, 0 omitidos.
- **Cobertura:** 93,14 % de instrucciones, 69,17 % de ramas y 93,30 % de líneas (JaCoCo, corte 2026-12-03).
- **Estilo:** 0 violaciones de Checkstyle (Google Java Style).
- **Pipeline:** CI ejecuta Checkstyle + pruebas + JaCoCo; CD despliega a Render y valida `/api/v1/estado` con `estado=OK` y `entorno=produccion`.
- **Evidencia:** `docs/presentacion/sustentacion-ejecutiva.md` y `docs/metrics/sprint-metrics-corte3.md`.
