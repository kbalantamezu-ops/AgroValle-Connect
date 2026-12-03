# Reporte de Métricas — Corte 3

| Campo | Valor |
| --- | --- |
| Proyecto | AgroValle Connect |
| Fecha de corte | 3 de diciembre de 2026 |
| Commit de referencia | `29d1d4a` (tag `v3.0.0-final`) |
| Entorno verificado | Producción — https://agrovalle-connect-mrv2.onrender.com |

> Este reporte separa las **métricas verificables de ingeniería y operación** de las **métricas ágiles que aún requieren export del tablero**. No se presentan cifras de Velocity, CFD o Lead Time sin datos de respaldo.

---

## 1. Resumen ejecutivo

| Indicador | Resultado |
| --- | --- |
| Pruebas automatizadas | **103** |
| Fallos / errores / omitidos | **0 / 0 / 0** |
| Cobertura de instrucciones | **93,14 %** |
| Cobertura de ramas | **69,17 %** |
| Cobertura de líneas | **93,30 %** |
| Violaciones de Checkstyle | **0** |
| Duración del CI | **0,8 min** |
| Commit → Producción verificado | **4,0 min** |
| Health check de Producción | **200 OK** |
| Base de datos en Producción | **PostgreSQL Connected** |

---

## 2. Métricas de calidad del código

**Comando de verificación:**

```bash
./mvnw clean verify
```

**Resultado:** `BUILD SUCCESS` — Checkstyle, compilación, pruebas y JaCoCo en verde.

| Métrica | Valor | Fuente |
| --- | --- | --- |
| Casos de prueba ejecutados | 103 | Surefire |
| Clases de prueba ejecutadas | 21 | Surefire |
| Archivos de prueba | 22 | `src/test/java` |
| Fallos | 0 | Surefire |
| Errores | 0 | Surefire |
| Pruebas omitidas | 0 | Surefire |
| Cobertura de instrucciones | 93,14 % (3.829 / 4.111) | JaCoCo |
| Cobertura de ramas | 69,17 % (83 / 120) | JaCoCo |
| Cobertura de líneas | 93,30 % (808 / 866) | JaCoCo |
| Umbral mínimo configurado | 60 % | `pom.xml` |
| Violaciones de Checkstyle | 0 | Checkstyle |
| Archivos Java de producción | 87 | `src/main/java` |
| Líneas de Java de producción | ~2.900 | `src/main/java` |

**Nota metodológica:** el cálculo de cobertura excluye `AgrovalleConnectApplication` y `DataInitializer`, tal como está configurado en el `pom.xml`, porque son clases de arranque y datos de ejemplo sin lógica de negocio representativa.

---

## 3. Métricas de producto y API

| Métrica | Valor | Fuente |
| --- | --- | --- |
| Historias de usuario del backlog | 15 | `docs/requirements/product-backlog-bdd.md` |
| Módulos funcionales | 5 | README |
| Páginas web | 5 | `src/main/resources/static` |
| Roles | 3 (`ADMIN`, `AGRICULTOR`, `COMPRADOR`) | `Rol.java` |
| Controladores REST | 11 | `@RestController` |
| Servicios | 11 | `@Service` |
| Repositorios | 8 | Spring Data JPA |
| Entidades | 10 | `@Entity` |
| Mapeos REST | 28 | Anotaciones `@GetMapping`, `@PostMapping`, `@PutMapping`, `@PatchMapping`, `@DeleteMapping` |

---

## 4. Métricas de CI/CD

### Integración Continua (CI)

- **Workflow:** `.github/workflows/ci.yml`
- **Disparadores:** push y pull request a `main` y `develop`.

| Etapa | Resultado |
| --- | --- |
| Checkout | OK |
| JDK 17 (Temurin) | OK |
| Checkstyle | 0 violaciones |
| `./mvnw verify` | 103 pruebas, 0 fallos |
| JaCoCo | Umbral ≥ 60 % cumplido |
| Reporte HTML | Artefacto `jacoco-report` |

**Duración observada:** **0,8 min** (run `46500206001`).

### Despliegue Continuo (CD)

- **Workflow:** `.github/workflows/cd.yml`
- **Disparadores:** push a `main` y ejecución manual.

| Etapa | Resultado |
| --- | --- |
| Quality gates | OK |
| Validación de secretos | OK |
| Deploy hook de Render | OK |
| Smoke test `/api/v1/estado` | OK |
| Entorno verificado | `produccion` |
| Versión verificada | `3.0.0-final` |

**Duración observada:** **4,0 min** de commit a Producción verificado (run `46500206109`).

### Producción

```json
{
  "aplicacion": "AgroValle Connect",
  "perfil": "production",
  "entorno": "produccion",
  "version": "3.0.0-final",
  "estado": "OK",
  "baseDatos": "PostgreSQL Connected"
}
```

**Interpretación:** Render ya ejecuta `SPRING_PROFILES_ACTIVE=production`; por eso `perfil` y `entorno` reflejan Producción. El perfil `staging` se conserva como alias compatible para despliegues antiguos, pero el servicio activo ya usa el perfil `production`.

---

## 5. Métricas de proceso (parciales)

| Sprint | Capacidad planificada | Fuente | Estado |
| --- | --- | --- | --- |
| Sprint 1 | 11 SP | `sprints/sprint-1/sprint-1-planning.md` | Documentado |
| Sprint 2 | 10 SP | `sprints/sprint-2/sprint-2-planning.md` | Documentado |
| Sprint 3 | 11 SP | `sprints/sprint-3/sprint-3-planning.md` | Planificación proyectada |

**Velocity completado, CFD y Lead/Cycle Time:** no se reportan porque requieren el historial de columnas, fechas de transición y Story Points completados del tablero de GitHub Projects. El tablero está siendo consolidado por el equipo; cuando se exporte, estas métricas se pueden calcular con datos reales.

**Lo que sí se puede afirmar:**

- 15 HUs priorizadas con MoSCoW.
- 3 sprints con review y retrospectiva documentados (Sprint 1–3); las planificaciones de cortes posteriores están en `sprints/missing-sprints-planning`.
- 4 integrantes.
- Tablero Kanban con columnas y WIP Limits definidos en el README.
- Política de ramas GitFlow documentada.

---

## 6. Cómo reproducir las métricas

```bash
# 1. Verificación completa
./mvnw clean verify

# 2. Reporte de cobertura HTML
# Abrir target/site/jacoco/index.html

# 3. Salud de Producción
curl -i https://agrovalle-connect-mrv2.onrender.com/api/v1/estado

# 4. Runs de GitHub Actions
# https://github.com/kbalantamezu-ops/AgroValle-Connect/actions
```

---

## 7. Conclusión

El corte 3 demuestra un producto con calidad verificable: **103 pruebas sin fallos, 93,14 % de cobertura de instrucciones, 0 violaciones de estilo, CI en menos de un minuto y despliegue a Producción verificado en cuatro minutos**. Las métricas ágiles quedan explícitamente pendientes de la exportación del tablero; no se sustituyen con estimaciones.
