"""
src/presets.py
--------------
Ejercicios de ejemplo precargados (3 por método = 9 en total).
"""

PRESETS = {
    "newton": [
        {
            "id": "newton_1",
            "title": "Ejercicio 1 — f(x) = x³ − 2x − 5",
            "description": "Raíz real ≈ 2.09455 · x₀ = 2",
            "fx": "x^3 - 2*x - 5",
            "dfx": "3*x^2 - 2",
            "x0": 2.0,
            "tolerance": 0.0001,
            "max_iter": 50,
        },
        {
            "id": "newton_2",
            "title": "Ejercicio 2 — f(x) = cos(x) − x",
            "description": "Punto fijo del coseno ≈ 0.73909 · x₀ = 1",
            "fx": "cos(x) - x",
            "dfx": "-sin(x) - 1",
            "x0": 1.0,
            "tolerance": 0.0001,
            "max_iter": 50,
        },
        {
            "id": "newton_3",
            "title": "Ejercicio 3 — f(x) = eˣ − 3x",
            "description": "Raíz ≈ 0.61906 · x₀ = 0.5",
            "fx": "exp(x) - 3*x",
            "dfx": "exp(x) - 3",
            "x0": 0.5,
            "tolerance": 0.0001,
            "max_iter": 50,
        },
    ],
    "secant": [
        {
            "id": "secant_1",
            "title": "Ejercicio 1 — f(x) = x³ − 2x − 5",
            "description": "Raíz ≈ 2.09455 · x₀=1, x₁=3",
            "fx": "x^3 - 2*x - 5",
            "x0": 1.0,
            "x1": 3.0,
            "tolerance": 0.0001,
            "max_iter": 50,
        },
        {
            "id": "secant_2",
            "title": "Ejercicio 2 — f(x) = x² − x − 2",
            "description": "Raíz = 2 · x₀=0, x₁=3",
            "fx": "x^2 - x - 2",
            "x0": 0.0,
            "x1": 3.0,
            "tolerance": 0.0001,
            "max_iter": 50,
        },
        {
            "id": "secant_3",
            "title": "Ejercicio 3 — f(x) = x·sin(x) − 1",
            "description": "Raíz ≈ 1.11416 · x₀=0.5, x₁=2",
            "fx": "x * sin(x) - 1",
            "x0": 0.5,
            "x1": 2.0,
            "tolerance": 0.0001,
            "max_iter": 50,
        },
    ],
    "fixed_point": [
        {
            "id": "fp_1",
            "title": "Ejercicio 1 — g(x) = (2x+5)^(1/3)",
            "description": "De x³=2x+5 · x₀=2",
            "gx": "(2*x + 5)^(1/3)",
            "fx": "x^3 - 2*x - 5",
            "x0": 2.0,
            "tolerance": 0.0001,
            "max_iter": 50,
        },
        {
            "id": "fp_2",
            "title": "Ejercicio 2 — g(x) = cos(x)",
            "description": "Punto fijo ≈ 0.73909 · x₀=0.5",
            "gx": "cos(x)",
            "fx": "cos(x) - x",
            "x0": 0.5,
            "tolerance": 0.0001,
            "max_iter": 100,
        },
        {
            "id": "fp_3",
            "title": "Ejercicio 3 — g(x) = (x + 2/x) / 2",
            "description": "√2 método babilónico · x₀=1",
            "gx": "(x + 2/x) / 2",
            "fx": "x^2 - 2",
            "x0": 1.0,
            "tolerance": 0.0001,
            "max_iter": 50,
        },
    ],
}
