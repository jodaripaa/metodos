# NumericalSolver — Métodos Numéricos

Aplicación web Flask para resolver ecuaciones usando métodos numéricos,
con visualización paso a paso, gráficas y exportación a PDF y Excel.

## Estructura del proyecto

```
numerical_solver/
├── app.py                      # Punto de entrada Flask (rutas y API)
├── requirements.txt            # Dependencias Python
├── README.md
│
├── src/
│   ├── methods/
│   │   ├── newton_raphson.py   # Método de Newton-Raphson
│   │   ├── secant.py           # Método de la Secante
│   │   └── fixed_point.py      # Método de Punto Fijo
│   │
│   ├── utils/
│   │   ├── math_parser.py      # Parser seguro de expresiones matemáticas
│   │   └── plotter.py          # Generador de gráficas (Matplotlib → base64)
│   │
│   ├── exports/
│   │   ├── pdf_exporter.py     # Exportador de reportes PDF (ReportLab)
│   │   └── excel_exporter.py   # Exportador de resultados Excel (openpyxl)
│   │
│   └── presets.py              # 9 ejercicios de ejemplo (3 por método)
│
├── templates/
│   └── index.html              # Template Jinja2 principal
│
└── static/
    ├── css/main.css            # Estilos (diseño oscuro)
    └── js/main.js              # Lógica del frontend
```

## Instalación y ejecución

```bash
cd numerical_solver
pip install -r requirements.txt
python app.py
```

La aplicación corre en: http://localhost:5050

## Métodos implementados

| Método            | Fórmula                                           | Convergencia   |
|-------------------|---------------------------------------------------|----------------|
| Newton-Raphson    | x₁ = x₀ − f(x₀)/f′(x₀)                          | Cuadrática     |
| Método Secante    | x₂ = x₁ − f(x₁)·(x₁−x₀)/(f(x₁)−f(x₀))         | Superlineal    |
| Punto Fijo        | x₁ = g(x₀)                                       | Lineal         |

## Funciones soportadas

En los campos de entrada puedes usar:
- `sin(x)`, `cos(x)`, `tan(x)`, `log(x)`, `sqrt(x)`, `exp(x)`, `abs(x)`
- `^` para potencias (ej: `x^3`)
- `pi`, `e` como constantes
- También acepta prefijo `Math.` (ej: `Math.cos(x)`)
