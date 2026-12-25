# Diseño de la cola de triaje

## Estructura de datos

`TriageQueue` utiliza tres instancias de `collections.deque`, una para cada nivel de triaje fijo. La operación de encolado agrega al final de la deque correspondiente, y las operaciones de desencolado y consulta del siguiente paciente revisan los niveles en orden de prioridad (1, luego 2 y luego 3) y actúan sobre el primer elemento de la primera deque que no esté vacía. Esto ofrece inserción y eliminación al inicio en tiempo constante, manteniendo de forma natural el orden FIFO dentro de cada nivel de prioridad. Por lo tanto, un paciente de nivel 1 que acaba de llegar queda antes que los pacientes de nivel 2 o 3 que ya estén esperando, sin volver a ordenar las entradas existentes.

Una sola deque no puede proporcionar directamente el orden de prioridad y, al mismo tiempo, mantener el orden FIFO dentro de cada nivel. Una lista ordenada podría representar ese orden, pero insertar pacientes puede requerir desplazar o reubicar elementos y tomar tiempo lineal. Las deques separadas se ajustan a las tres clases de prioridad fijas y evitan ese costo. `list_queue()` recorre las deques en orden de prioridad y devuelve una lista nueva; `stats()` informa la longitud de cada deque, incluidos los conteos en cero.

## Trabajadores concurrentes

La CLI actual es de un solo hilo y no garantiza seguridad para múltiples hilos. En un servicio con varios trabajadores, las operaciones de encolado y desencolado deben sincronizar el acceso a la cola compartida mediante el mismo bloqueo (o una transacción atómica equivalente). Para desencolar, el trabajador debe mantener ese bloqueo mientras comprueba los niveles de prioridad y elimina el primer paciente de la primera deque no vacía, como una única operación indivisible. El paciente se elimina antes de que el trabajador lo informe o lo entregue. Así, un segundo trabajador no puede ver y retirar al mismo paciente, y la llegada simultánea de un paciente crítico no puede intercalarse entre la selección del nivel y la eliminación del paciente. La operación de agregar a la cola también debe ejecutarse bajo el mecanismo de sincronización para mantener coherente el estado compartido.
