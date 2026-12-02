# Decisión del modelo de ECU911

El PSet 3 eligió el **bosque aleatorio regularizado** de la corrida MLflow `0c40681fa7d54d56a75a95cd8ee29f5e` para estimar el volumen de emergencias por cantón y día a tres días de anticipación. La versión usa 100 árboles, profundidad máxima 12, mínimo 20 observaciones por hoja y semilla 42.

| Candidato | MAE de prueba (emergencias por cantón y día) |
|---|---:|
| Mediana del entrenamiento | 36,630104 |
| Ridge, α = 10 | 7,336582 |
| Red neuronal de 64 unidades | 5,947196 |
| Bosque regularizado | **5,632802** |

El bosque obtuvo el menor MAE y redujo el error de la línea base en **84,62 %**. Se usaron 337.120 filas de entrenamiento y 84.448 de prueba, con corte el **17 de agosto de 2025** y una separación de tres días para las etiquetas. En la validación temporal de tres pliegues obtuvo un MAE medio de **6,181659**. La selección también utilizó la prueba inicial. Para evaluar un uso operativo se necesita un período posterior reservado. El objetivo es volumen diario, y las alertas de demanda alta requieren evaluación propia. [Experimentos del PSet 3](../../../laboratorios/semana-11-sesion-01/README.md#ejercicio-3-el-registro-de-tu-proyecto) · [Validación temporal](../../../laboratorios/semana-11-sesion-02/README.md)

## Correspondencia con el servicio

| Evidencia | Identificador |
|---|---|
| Corrida original elegida en PSet 3 | `0c40681fa7d54d56a75a95cd8ee29f5e` |
| Versión 1 promovida en el registro histórico del PSet 4 | `564e0872f87e4c48801b363c9014425c` |
| SHA-256 del CSV que usaron ambas corridas | `0a60005c287f3607254b4ded1014146c2deadc793372c75a4bd54b1d2ec34861` |
| SHA-256 de las predicciones del PSet 3 | `9b51881509a3a0d214a8d89958b4b3eff5323f3aca0e946e5c3c2f635be533b8` |

Se cargó el artefacto original y se compararon sus **84.448 predicciones** con las del modelo exportado de la versión 1. El MAE coincidió y la diferencia absoluta máxima entre predicciones fue inferior a **5 × 10⁻¹³**. La huella de predicciones se calcula siguiendo el orden de las filas de prueba, con redondeo a cuatro decimales y representación binaria float64 little-endian. Coincidió en ambos modelos.

En un registro nuevo, `python -m servicio.registrar_modelo --arboles 100 --reproducir-pset3` verifica las huellas del CSV y de las predicciones antes de registrar. La corrida nueva guarda el identificador original en la etiqueta `run_id_pset3` y la huella en `huella_predicciones_pset3`. Al verificar el servicio se coteja su `run_id` con la corrida resuelta por MLflow y se revisa la etiqueta de origen. [Pasos de reproducción y comprobación](../README.md#cómo-correr-el-servicio)
