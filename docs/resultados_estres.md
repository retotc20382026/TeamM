Entorno de medición: Windows 10, Python 3.15.2, Intel64 Family 6 Model 158 Stepping 13, GenuineIntel

| Algoritmo | Prueba | Tiempo | Detalle |
|---|---|---|---|
| Carga módulo 1 | Trie con catálogo de calles + log de tráfico | 274.3 ms |  |
| Carga módulo 2 | Grafo dirigido + grafo para DAG | 575.8 ms |  |
| Carga módulo 3 | Nodos y calles con capacidad | 328.9 ms |  |
| Carga módulo 4 | Suministros y matriz TSP | 0.4 ms |  |
| Trie | 1,000 consultas · catálogo de 10,878 calles | 2.2 µs por consulta | 0 consultas sin coincidencias |
| KMP | Registro de 1,000,000 caracteres | 61.1 ms (mediana de 5, máx. 93.7 ms) | 1,172 coincidencias |
| KMP | Registro de 10,000,000 caracteres | 514.5 ms (mediana de 3, máx. 517.4 ms) | 7,196 coincidencias |
| Dijkstra | 10 pares aleatorios · 57,173 cruces · 125,962 aristas dirigidas | 74.8 ms (mediana de 10, máx. 130.0 ms) |  |
| DAG (camino crítico) | 57,173 cruces · 125,962 aristas dirigidas | 79.5 ms (mediana de 5, máx. 86.2 ms) |  |
| DAG (mínimo) | 57,173 cruces · 125,962 aristas dirigidas | 77.0 ms (mediana de 5, máx. 83.1 ms) |  |
| Kruskal | 57,173 nodos · 84,197 calles | 139.6 ms (mediana de 5, máx. 224.5 ms) | 57,172 tramos, 3,003 km, conexo: True |
| Edmonds-Karp | 5 pares aleatorios · 57,173 cruces · 125,962 aristas dirigidas | 191.1 ms (mediana de 5, máx. 282.9 ms) | flujos de 1,200, 1,200, 600, 1,800, 300 autos/h |
| Mochila 0/1 | 1,000 suministros · capacidad 9,000 | 1,155.3 ms (mediana de 3, máx. 1,166.0 ms) | valor 175,075 |
| Mochila 0/1 | 20 suministros del archivo · capacidad 100 | 0.2 ms (mediana de 20, máx. 0.2 ms) | valor 793 |
| TSP con poda | 10 puntos de la ciudad | 4.3 ms | 21,080 podadas, 8,700 exploradas, 70.8 % podado |
| TSP con poda | 12 puntos de la ciudad | 42.3 ms | 225,703 podadas, 76,942 exploradas, 74.6 % podado |
| TSP con poda | 15 puntos de la ciudad | 225.9 ms | 1,498,309 podadas, 305,206 exploradas, 83.1 % podado |
