"""English and Spanish guides for the first 20 Desktop tools."""
from aeris.tool_guides import Guide


ENGLISH = {
    'Hub': Guide(
        'Start here to open a tool or return to a conversation.',
        'Ollama is optional. Install it only if you want to use local AI features.',
        'Open “Início”. Use a shortcut or go to “Ferramentas” to search by name or category. In “Conversar”, write a request before choosing how to send it.',
        'The tool opens in Desktop. Moving a draft from “Início” to “Conversar” leaves it unsent.',
        'If a task is in progress, finish or stop it before moving another draft.'),
    'Spotlight': Guide(
        'Use Spotlight when you want a floating shortcut to enabled tools.',
        'Enable the icon in “Configurações” and enable at least one tool you want to access.',
        'Choose a position, size and opacity. Review the preview and save. Click the icon to open the panel and press Escape to close it.',
        'The panel opens enabled tools. Add tools to your favorites to find them in the library.',
        'If the icon is hidden in this session, check its visibility settings in “Configurações”.'),
    'Health': Guide(
        'Check how many resources Aeris uses when it seems slow.',
        'Open the diagnostics while Aeris is running. The system determines which measurements are available.',
        'Start a measurement and wait for the reading. Compare readings in similar circumstances, such as before and after opening a tool.',
        'The window shows CPU, memory and active modules for Aeris itself. A CPU reading of 100% represents one logical core.',
        'If a measurement shows as unavailable, the system could not provide that reading.'),
    'Backup': Guide(
        'Use Backup before changing preferences or when restoring a protected copy.',
        'Choose a trusted folder or file. Data protected by DPAPI requires the original Windows profile.',
        'Choose the destination, authorize export of the available items and review the result. To restore, open the backup, review its items and confirm the one you selected.',
        'Aeris creates a local file containing supported items. Session rules and drafts are included only if they belong to an available export item.',
        'If the vault is open, lock it before retrying the restore. Check which Windows profile created the backup.'),
    'Bridge': Guide(
        'Use Bridge to run an available local text workflow.',
        'Enable Bridge and the tools used in the workflow. Reading from Capture or Snippets requires permission when you select either source.',
        'Choose an operation and a source. For example, try Expand → Text with manually entered text. Review the preview and confirm saving or copying if you want to proceed.',
        'The result appears in memory. Copying and saving need separate permissions. An email draft stays in Aeris until you copy it.',
        'If the source is empty or blocked, select a saved record or enter your text manually.'),
    'Focus': Guide(
        'Set aside time to concentrate or take a break.',
        'Keep Aeris running while the timer counts down.',
        'Choose a mode and duration. Use “Iniciar” to start, pause as needed and use “Retomar” to resume. Try a 25-minute session first.',
        'Aeris records completed timers in the session. You can start the next timer when you are ready.',
        'Closing the window pauses an active timer. Reopen Focus and resume. Optional sounds depend on the system settings.'),
    'Workspace': Guide(
        'Group shortcuts for contexts such as study or work.',
        'Choose Aeris tools and, if needed, HTTP or HTTPS URLs.',
        'Create a workspace and add your references. Activate it to use your selection in the quick panel. To open a link, review its address and confirm.',
        'Shortcut lists are available during this session. Your browser may connect to the network when you open a link.',
        'If a tool is missing from the quick panel, check that the tool is enabled and included in the active workspace.'),
    'Checklist': Guide(
        'Plan tasks and add priorities or due dates when needed.',
        'Create a list in Checklist before adding tasks directly or through the conversation.',
        'Create or choose a list. Enter a title, priority and due date in day/month/year order (for example, 22/01/2027). Select a task to edit it or mark it complete.',
        'Due dates stay with the tasks. To keep the contents, use the protected copy option available in the session.',
        'If a request in the conversation fails, check the exact list name and due date. Use Reminder if you want an alert.'),
    'Reminder': Guide(
        'Set a local alert for a time when Aeris will be open.',
        'Keep Aeris running. Reminder uses the Windows clock.',
        'Enter a description and the delay in minutes. Enable the visual alert if you want it. Check the status or reschedule an entry that is still pending.',
        'The list shows pending, past-due and canceled reminders. The on-screen alert uses generic wording.',
        'If the computer sleeps or the clock changes, the actual timing may vary. Open the list to check the reminder status.'),
    'Routine': Guide(
        'Repeat the same short sequence of local transformations.',
        'Enable Routine, Bridge and the tools needed by the selected operations.',
        'Name your sequence, order the steps and enter some sample text. Review and confirm the run. Check the final result before copying.',
        'The sequence stays in the session. The routine definition saves the steps and leaves out the input text and results.',
        'If an operation can only finish the workflow, move it to the end and check the order.'),
    'Vault': Guide(
        'Keep protected test notes in the current Windows profile.',
        'Use Windows with DPAPI and the profile that created the vault. Use fictional notes in this version.',
        'Open the vault and select “Desbloquear nesta sessão”. Create a test note, then use “Salvar” to save it. Check the saved note and lock the vault when finished.',
        'Windows protects saved notes. Aeris can discard unsaved drafts.',
        'If your Windows account changed or another Aeris instance has the vault open, check the profile and close the other instance.'),
    'Capture': Guide(
        'Save a passage, a quick idea or a result you have reviewed.',
        'Open Capture or the “Anotações” tab. Enter only text you intend to provide.',
        'Enter a title and the content, then save. To find the note again, return to the list or use an authorized search.',
        'Aeris creates a note for this session. Searching its contents requires the relevant feature and read permission.',
        'If the list has not changed, check that you saved the note. The context editor can hold an unsaved draft.'),
    'Timeline': Guide(
        'Build a dated history of events you enter yourself.',
        'Enter a title and a date and time in YYYY-MM-DD HH:MM format.',
        'Create an event, enter the date, time and category, and save. Filter by date or text to find entries.',
        'Aeris lists entries in reverse chronological order using the dates you provided.',
        'If Aeris rejects a date, check its format and make sure the end of the filter is on or after the start.'),
    'Ideas': Guide(
        'Collect proposals and track their progress.',
        'Enter a title and category. You can add a description and change the status later.',
        'Create an idea, choose a category and save it. Filter by status to find it again and edit the next steps.',
        'Entries stay in the session. Create a protected copy when you want to keep a saved entry.',
        'If an entry does not appear, clear the status filter and check the saved category.'),
    'Bookmarks': Guide(
        'Save links and review their destinations before opening them.',
        'Use Windows with DPAPI. Enter HTTP or HTTPS URLs without credentials.',
        'Select “Desbloquear”, then add and save a title and URL. Select a bookmark, check the URL and confirm that you want to open it.',
        'Windows protects the bookmark in your profile. Your browser may connect to the network and keep a history of visited pages.',
        'If Aeris rejects an address, remove spaces and credentials. Check the source before you trust an accepted URL.'),
    'Autofill': Guide(
        'Reuse one field from a sample profile you prepared.',
        'Use Windows with DPAPI. Use sample values for name, email address, phone number, organization and job title.',
        'Select “Desbloquear” and save a sample profile. Select a field, check the preview, then authorize and confirm the copy.',
        'Aeris copies one field to the clipboard. Paste it into the destination yourself.',
        'If the button does not copy, check the field selection and permission. Windows clipboard history may retain the value.'),
    'Clipboard': Guide(
        'Keep selected clipboard text close at hand.',
        'Grant clipboard read or write permission separately, as needed.',
        'Copy sample text in Windows. In Aeris, click “Capturar texto atual” and pin the items you want to find again.',
        'The collection stays in memory. Windows has a separate clipboard history that may retain copied text.',
        'If the capture is empty, check that the clipboard contains plain text and that read permission is granted.'),
    'Snippets': Guide(
        'Reuse short text such as replies, instructions or sample signatures.',
        'Create at least one snippet. Copying requires permission and confirmation.',
        'Add a title and text and save. Search for the snippet and review it before copying.',
        'The snippet stays in the session. Copying sends the selected text to the Windows clipboard.',
        'If a snippet is missing, try a different search term or check whether it was saved in Capture.'),
    'Expand': Guide(
        'Replace abbreviations in text you enter.',
        'Create a supported code and enter the full text it should expand to.',
        'Create a rule, type or paste sample input and run the expansion. Review the preview before copying.',
        'Aeris expands the text in one pass and keeps unrecognized codes as written.',
        'If a code did not expand, check its prefix and make sure the entire code occurs as a separate word in the input.'),
    'Convert': Guide(
        'Convert quantities such as meters to centimeters.',
        'Choose units from the same category and enter a valid number.',
        'Select “Comprimento”, then choose meters (m) as the starting unit and centimeters (cm) as the destination. Enter 2 and select “Converter”.',
        'This example returns 200 cm. “Inverter unidades” swaps the units so that you can convert in the opposite direction.',
        'If Aeris rejects a value, check the decimal separator and any limits for the category, such as absolute zero for temperatures.'),
}


SPANISH = {
    'Hub': Guide(
        'Empieza aquí para abrir una herramienta o volver a la conversación.',
        'Ollama es opcional. Instálalo solo si quieres usar las funciones de IA local.',
        'Abre “Início”. Usa un acceso directo o entra en “Ferramentas” para buscar por nombre o categoría. En “Conversar”, escribe una solicitud antes de elegir cómo enviarla.',
        'La herramienta se abre en Desktop. Al mover un borrador de “Início” a “Conversar”, el texto queda pendiente de envío.',
        'Si hay una tarea en curso, termínala o detenla antes de mover otro borrador.'),
    'Spotlight': Guide(
        'Usa Spotlight para abrir herramientas activadas desde un acceso flotante.',
        'Habilita el icono en “Configurações” y activa al menos una herramienta que quieras abrir.',
        'Elige la posición, el tamaño y la opacidad. Revisa la vista previa y guarda. Pulsa el icono para abrir el panel y Escape para cerrarlo.',
        'El panel abre herramientas activadas. Puedes marcar una herramienta como favorita para encontrarla en la biblioteca.',
        'Si el icono está oculto en esta sesión, revisa las opciones de visibilidad en “Configurações”.'),
    'Health': Guide(
        'Consulta cuánto consume Aeris si notas que funciona despacio.',
        'Abre el diagnóstico mientras Aeris está en ejecución. El sistema determina qué mediciones están disponibles.',
        'Inicia una medición y espera la lectura. Compara situaciones similares, como antes y después de abrir una herramienta.',
        'La ventana muestra la CPU, la memoria y los módulos activos de Aeris. Una lectura de CPU del 100% representa un núcleo lógico.',
        'Si una medición aparece como no disponible, el sistema no pudo proporcionar esa lectura.'),
    'Backup': Guide(
        'Usa Backup antes de cambiar preferencias o para restaurar una copia protegida.',
        'Elige una carpeta o un archivo de confianza. Los datos protegidos por DPAPI requieren el perfil de Windows original.',
        'Elige el destino, autoriza la exportación de los elementos disponibles y revisa el resultado. Para restaurar, abre la copia, revisa el contenido y confirma solo el elemento seleccionado.',
        'Aeris crea un archivo local con los elementos compatibles. Las reglas y los borradores de sesión forman parte de la copia solo si pertenecen a un elemento exportable.',
        'Si la caja fuerte está abierta, bloquéala antes de repetir la restauración. Revisa qué perfil de Windows creó la copia.'),
    'Bridge': Guide(
        'Aplica un flujo local de texto que ya esté disponible.',
        'Activa Bridge y las herramientas que intervienen. Leer de Capture o de Snippets requiere autorización cuando eliges ese origen.',
        'Elige la operación y el origen. Por ejemplo, usa Expand → Text con texto introducido manualmente. Revisa la vista previa y confirma si quieres guardar o copiar.',
        'El resultado aparece en memoria. Guardar y copiar requieren permisos separados. Un borrador de correo permanece en Aeris hasta que lo copias.',
        'Si el origen está vacío o bloqueado, selecciona un registro guardado o introduce el texto manualmente.'),
    'Focus': Guide(
        'Reserva un periodo de concentración o de descanso.',
        'Mantén Aeris en ejecución durante la cuenta atrás.',
        'Elige un modo y una duración. Pulsa “Iniciar”, pausa cuando lo necesites y usa “Retomar” para continuar. Para empezar, prueba una sesión de 25 minutos.',
        'Aeris registra los temporizadores completados en la sesión. Puedes iniciar el siguiente cuando quieras.',
        'Cerrar la ventana pausa el temporizador activo. Vuelve a abrir Focus y reanúdalo. El sonido opcional depende de la configuración del sistema.'),
    'Workspace': Guide(
        'Agrupa accesos directos por contexto, como estudio o trabajo.',
        'Elige herramientas de Aeris y, si las necesitas, direcciones HTTP o HTTPS.',
        'Crea un espacio y añade tus referencias. Actívalo para usar la selección en el panel rápido. Para abrir un enlace, revisa la dirección y confirma.',
        'Las listas de accesos están disponibles durante la sesión. El navegador puede conectarse a la red cuando abres un enlace.',
        'Si falta una herramienta en el panel rápido, comprueba que esté activada e incluida en el espacio activo.'),
    'Checklist': Guide(
        'Planifica tareas y añade fechas límite o prioridades cuando lo necesites.',
        'Crea una lista en Checklist antes de añadir tareas de forma directa o desde la conversación.',
        'Crea o elige una lista. Introduce el título, la prioridad y la fecha límite en formato DD/MM/AAAA. Selecciona una tarea para editarla o marcarla como completada.',
        'Las fechas límite se guardan con las tareas. Para conservar el contenido, usa la opción de copia protegida disponible durante la sesión.',
        'Si falla una solicitud en la conversación, comprueba el nombre exacto de la lista y la fecha. Usa Reminder si necesitas un aviso.'),
    'Reminder': Guide(
        'Programa un aviso local para cuando Aeris esté abierto.',
        'Mantén Aeris en ejecución. Reminder toma como referencia el reloj de Windows.',
        'Escribe una descripción e indica cuánto falta en minutos. Activa el aviso visual si lo deseas. Consulta el estado o reprograma un aviso pendiente.',
        'La lista muestra avisos pendientes, vencidos y cancelados. El mensaje que aparece en pantalla es genérico.',
        'Si el equipo entra en suspensión o cambia la hora, el momento del aviso puede variar. Abre la lista para comprobar el estado.'),
    'Routine': Guide(
        'Repite la misma secuencia breve de transformaciones locales.',
        'Activa Routine, Bridge y las herramientas de las operaciones elegidas.',
        'Pon un nombre a la secuencia, ordena las etapas e introduce un texto de ejemplo. Revisa y confirma la ejecución. Comprueba el resultado final antes de copiarlo.',
        'La secuencia permanece en la sesión. La definición de la rutina guarda los pasos y deja fuera el texto de entrada y los resultados.',
        'Si una etapa solo puede cerrar el flujo, muévela al final y revisa el orden.'),
    'Vault': Guide(
        'Guarda notas de prueba protegidas en el perfil de Windows actual.',
        'Usa Windows con DPAPI y el perfil con el que se creó la caja fuerte. Usa notas ficticias en esta versión.',
        'Abre la caja fuerte y selecciona “Desbloquear nesta sessão”. Crea una nota de prueba y pulsa “Salvar”. Revisa la nota guardada y bloquea la caja fuerte al terminar.',
        'Windows protege las notas guardadas. Aeris puede descartar los borradores sin guardar.',
        'Si cambiaste de cuenta de Windows o la caja fuerte está abierta en otra instancia de Aeris, revisa el perfil y cierra la otra instancia.'),
    'Capture': Guide(
        'Guarda un fragmento, una idea rápida o un resultado revisado.',
        'Abre Capture o la pestaña “Anotações”. Introduce solo el texto que quieras proporcionar.',
        'Escribe un título y el contenido y guarda la nota. Para encontrarla otra vez, vuelve a la lista o usa una búsqueda autorizada.',
        'Aeris crea una nota para la sesión. Buscar en su contenido requiere habilitar la función y autorizar la lectura.',
        'Si la lista sigue igual, comprueba que guardaste la nota. El editor de contexto puede contener un borrador sin guardar.'),
    'Timeline': Guide(
        'Construye un historial con las fechas de eventos que registras manualmente.',
        'Indica un título, una fecha y una hora en formato AAAA-MM-DD HH:MM.',
        'Crea un evento, introduce la fecha, la hora y la categoría y guarda. Usa los filtros de fecha o de texto para encontrar entradas.',
        'Aeris muestra las entradas en orden cronológico inverso según las fechas que indicaste.',
        'Si Aeris rechaza una fecha, comprueba el formato y asegúrate de que el final del intervalo no sea anterior al inicio.'),
    'Ideas': Guide(
        'Organiza propuestas y sigue su evolución.',
        'Introduce un título y una categoría. Puedes añadir una descripción y cambiar el estado más adelante.',
        'Crea una idea, elige una categoría y guarda. Filtra por estado para recuperarla y editar los pasos siguientes.',
        'Los registros permanecen en la sesión. Crea una copia protegida cuando quieras conservar un registro guardado.',
        'Si falta un registro, borra el filtro de estado y revisa la categoría guardada.'),
    'Bookmarks': Guide(
        'Guarda enlaces y revisa el destino antes de abrirlos.',
        'Usa Windows con DPAPI. Introduce direcciones HTTP o HTTPS sin credenciales.',
        'Selecciona “Desbloquear”, añade un título y la dirección y guarda. Selecciona un marcador, revisa la URL y confirma la apertura.',
        'Windows protege el marcador en tu perfil. El navegador puede conectarse a la red y guardar el historial de las páginas que visitas.',
        'Si se rechaza una dirección, quita los espacios y las credenciales. Comprueba el origen de una URL antes de confiar en ella.'),
    'Autofill': Guide(
        'Reutiliza un campo de un perfil ficticio que hayas preparado.',
        'Usa Windows con DPAPI. Introduce valores de ejemplo para el nombre, el correo, el teléfono, la organización y el cargo.',
        'Selecciona “Desbloquear” y guarda un perfil de ejemplo. Selecciona un campo, revisa la vista previa, autoriza la copia y confirma.',
        'Aeris copia un campo al portapapeles. Pégalo manualmente en el destino.',
        'Si el botón no copia el campo, revisa la selección y el permiso. El historial del portapapeles de Windows puede conservar el valor.'),
    'Clipboard': Guide(
        'Conserva a mano los textos que elijas capturar.',
        'Autoriza por separado la lectura y la escritura del portapapeles según lo necesites.',
        'Copia un texto de ejemplo en Windows. En Aeris, pulsa “Capturar texto atual” y fija los elementos que quieras encontrar después.',
        'La colección queda en memoria. Windows tiene un historial separado que puede conservar los textos copiados.',
        'Si la captura sale vacía, comprueba que el portapapeles tenga texto sin formato y que la lectura esté autorizada.'),
    'Snippets': Guide(
        'Reutiliza textos breves como respuestas, instrucciones o firmas de ejemplo.',
        'Crea al menos un fragmento. Para copiarlo, se requiere autorización y confirmación.',
        'Añade un título y el texto y guarda. Busca el fragmento y revísalo antes de copiarlo.',
        'El fragmento queda en la sesión. Al copiarlo, el texto seleccionado pasa al portapapeles de Windows.',
        'Si no encuentras un fragmento, prueba con otro término o revisa si lo guardaste en Capture.'),
    'Expand': Guide(
        'Sustituye abreviaturas en el texto que introduzcas.',
        'Registra un código admitido y el texto completo que lo sustituirá.',
        'Crea una regla, escribe o pega un texto de ejemplo y ejecuta la expansión. Revisa la vista previa antes de copiarla.',
        'Aeris expande el texto en una sola pasada y conserva los códigos desconocidos tal como aparecen.',
        'Si un código no se expande, revisa su prefijo y comprueba que aparezca como una palabra completa en el texto.'),
    'Convert': Guide(
        'Convierte cantidades, por ejemplo, metros a centímetros.',
        'Elige unidades de la misma categoría e introduce un número válido.',
        'Selecciona “Comprimento”, elige metros (m) como unidad de origen y centímetros (cm) como destino. Introduce 2 y pulsa “Converter”.',
        'El ejemplo devuelve 200 cm. “Inverter unidades” intercambia las unidades para convertir en sentido contrario.',
        'Si Aeris rechaza un valor, comprueba el separador decimal y los límites de la categoría, como el cero absoluto en temperatura.'),
}
