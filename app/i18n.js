// UI language. Keys are the English strings themselves, so the English dictionary is the source
// and a missing translation falls back to readable English rather than to a key name.
//
// What is translated: every label, button, heading, status, message and hint the interface renders.
// What is not: the catalogue's own text — repository names, descriptions, role and area titles,
// pack domains — because that is data with a source and a date, and machine-translating it would
// invent claims. `docs/I18N.md` records that boundary.

export const LANGS = [
  { code: 'auto', label: 'Automatic', english: 'Automatic' },
  { code: 'en', label: 'English', english: 'English' },
  { code: 'fr', label: 'Français', english: 'French' },
  { code: 'es', label: 'Español', english: 'Spanish' },
];

const FR = {
  // shell
  'Skip to content': 'Aller au contenu',
  'Search the catalogue': 'Rechercher dans le catalogue',
  'Colour theme': 'Thème de couleur',
  'Colour theme: system': 'Thème : système',
  'Colour theme: light': 'Thème : clair',
  'Colour theme: dark': 'Thème : sombre',
  Search: 'Rechercher',
  Packs: 'Packs',
  Roles: 'Rôles',
  Plan: 'Plan',
  More: 'Plus',
  'A new version is ready.': 'Une nouvelle version est prête.',
  Reload: 'Recharger',
  'Loading the catalogue…': 'Chargement du catalogue…',
  'Reading the offline bundle.': 'Lecture du paquet hors ligne.',
  'Main': 'Principal',

  // search
  'Offline catalogue': 'Catalogue hors ligne',
  'Find the {word}': 'Trouver le {word}',
  'repository': 'dépôt',
  'to open': 'à ouvrir',
  'Ask in your own words. The ranking is the same one the command line uses — same data, same date, {n} repositories.':
    'Posez la question avec vos mots. Le classement est celui de la ligne de commande — mêmes données, même date, {n} dépôts.',
  'e.g. load testing a checkout flow': 'ex. tester la charge d’un parcours d’achat',
  '{n} repos · verified {date}': '{n} dépôts · vérifié le {date}',
  'Clear search': 'Effacer la recherche',
  'Filters': 'Filtres',
  'Any licence': 'Toute licence',
  'Permissive only': 'Permissive seulement',
  'Agent skills': 'Compétences d’agent',
  'Active only': 'Actifs seulement',
  'repositories': 'dépôts',
  'roles': 'rôles',
  'plan areas': 'domaines du plan',
  'packs': 'packs',
  'What this is.': 'Ce que c’est.',
  'A curated, dated catalogue — not a search engine over GitHub. It knows {n} repositories and says so when the answer is not one of them.':
    'Un catalogue curé et daté — pas un moteur de recherche sur GitHub. Il connaît {n} dépôts et le dit quand la réponse n’en fait pas partie.',
  'Nothing in the catalogue answers that.': 'Rien dans le catalogue ne répond à cela.',
  'That is a real answer, not an error: {n} curated rows, twenty per domain. Try a broader phrase, or browse the packs.':
    'C’est une vraie réponse, pas une erreur : {n} lignes curées, vingt par domaine. Essayez une formulation plus large, ou parcourez les packs.',
  '{n} answers · verified {date}': '{n} réponses · vérifié le {date}',
  'because:': 'parce que :',
  'pack-level match, no repository names your words': 'correspondance au niveau du pack, aucun dépôt ne cite vos mots',
  'A listing is not an endorsement. Nothing here was executed. Read the licence before copying code.':
    'Une fiche n’est pas une recommandation. Rien ici n’a été exécuté. Lisez la licence avant de copier du code.',
  'Save': 'Enregistrer',
  'Saved': 'Enregistré',
  'Remove from saved': 'Retirer des enregistrés',
  'Compare': 'Comparer',
  'In compare': 'Dans la comparaison',
  'Add to compare': 'Ajouter à la comparaison',
  'Remove from compare': 'Retirer de la comparaison',

  // packs and roles
  'Capability packs': 'Packs de compétences',
  '{n} packs, twenty rows each: rows 1–5 are hand-picked entry points, the rest follow the automated signal. Every pack names its own gaps.':
    '{n} packs de vingt lignes : les lignes 1 à 5 sont des points d’entrée choisis à la main, le reste suit le signal automatique. Chaque pack nomme ses propres manques.',
  'No pack {code}.': 'Aucun pack {code}.',
  'Open Packs to see the list.': 'Ouvrez Packs pour voir la liste.',
  'All packs': 'Tous les packs',
  '{n} rows': '{n} lignes',
  '{n}% permissive': '{n} % permissives',
  '{n} roles': '{n} rôles',
  'Each role has a primary pack and an adjacent one at the boundary it shares with another discipline. Tap a role for its twenty, then read the adjacent pack.':
    'Chaque rôle a un pack principal et un pack adjacent à la frontière qu’il partage avec une autre discipline. Touchez un rôle pour ses vingt lignes, puis lisez le pack adjacent.',
  'Unknown role {id}.': 'Rôle inconnu {id}.',
  'Open Roles to see the list.': 'Ouvrez Rôles pour voir la liste.',
  'All roles': 'Tous les rôles',
  'Primary pack — {code}': 'Pack principal — {code}',
  'Adjacent pack — {code}': 'Pack adjacent — {code}',
  'Where this role meets the next discipline. Read these when the work crosses the boundary.':
    'Là où ce rôle rencontre la discipline suivante. À lire quand le travail franchit la frontière.',

  // a row
  'Search back': 'Recherche',
  'No row called “{slug}”.': 'Aucune ligne nommée « {slug} ».',
  'Rows are addressed by their owner/name slug, for example gatling/gatling. Search for it instead.':
    'Les lignes sont adressées par leur identifiant propriétaire/nom, par exemple gatling/gatling. Cherchez-la plutôt.',
  ' — no push in the last year': ' — aucun commit depuis un an',
  ' — read-only, kept for the record': ' — en lecture seule, conservé pour mémoire',
  'Repository': 'Dépôt',
  'Type': 'Type',
  'Licence': 'Licence',
  'State': 'État',
  'Quality': 'Qualité',
  'Verified': 'Vérifié',
  'none detected': 'aucune détectée',
  "the catalogue's own signal, not a review": 'le signal propre au catalogue, pas un avis',
  '{n} days ago': 'il y a {n} jours',
  '{n} day ago': 'il y a {n} jour',
  'Open on GitHub ↗': 'Ouvrir sur GitHub ↗',
  'Copy link': 'Copier le lien',
  'What the catalogue says it is': 'Ce que le catalogue en dit',
  'Planning areas it can serve ({n})': 'Domaines de planification qu’il peut servir ({n})',
  'Something wrong with this row?': 'Un problème avec cette ligne ?',
  'Verified is not infallible: licences change, repositories move, and a row can be the wrong fit for the words that found it. The issue this opens carries the slug and the date, so nobody has to guess which row you mean.':
    'Vérifié n’est pas infaillible : les licences changent, les dépôts déménagent, et une ligne peut ne pas convenir aux mots qui l’ont trouvée. Le ticket ouvert porte l’identifiant et la date, pour que personne n’ait à deviner de quelle ligne il s’agit.',
  'Report this row': 'Signaler cette ligne',

  // plan
  'The 72 areas from the App Planning Master System, offline. Mark each one done or deliberately skipped — a written skip is a decision, an untouched row is a default.':
    'Les 72 domaines du App Planning Master System, hors ligne. Marquez chacun comme fait ou volontairement écarté — un écart écrit est une décision, une ligne intacte est un défaut.',
  '{pct}% decided': '{pct} % décidés',
  '{n} of {m} decided': '{n} sur {m} décidés',
  '{done} done · {skipped} skipped · {open} untouched': '{done} faits · {skipped} écartés · {open} intacts',
  '✓ Done': '✓ Fait',
  '⊘ Skipped': '⊘ Écarté',
  '○ Open': '○ Ouvert',
  'Cycle status for {title}, currently {status}': 'Changer l’état de {title}, actuellement {status}',
  'Click to cycle: open → done → skipped': 'Cliquez pour faire défiler : ouvert → fait → écarté',
  'Export plan': 'Exporter le plan',
  'Reset plan': 'Réinitialiser le plan',
  'Unknown area {id}.': 'Domaine inconnu {id}.',
  'Open Plan to see the list.': 'Ouvrez Plan pour voir la liste.',
  'Layer {n}': 'Couche {n}',
  'always required': 'toujours requis',
  'conditional — {trigger}': 'conditionnel — {trigger}',
  'trigger-based': 'déclenché par un événement',
  'Accountable': 'Responsable',
  'Consulted': 'Consultés',
  'Pack': 'Pack',
  'Status: {state} — tap to change': 'État : {state} — touchez pour changer',
  'done': 'fait',
  'skipped': 'écarté',
  'untouched': 'intact',
  'Purpose': 'Objectif',
  'Requirement': 'Exigence',
  'Options': 'Options',
  'Depends on': 'Dépend de',
  'Risks': 'Risques',
  'Evidence': 'Preuves',
  'Acceptance': 'Critères d’acceptation',
  'Lifecycle': 'Cycle de vie',
  'Source: app-planning/MASTER.md · nine fields per area.': 'Source : app-planning/MASTER.md · neuf champs par domaine.',

  // more
  'Everything else: coverage audit, comparison, saved rows, and what this app does not know.':
    'Tout le reste : audit de couverture, comparaison, lignes enregistrées, et ce que cette application ne sait pas.',
  'Capability audit': 'Audit des compétences',
  'coverage': 'couverture',
  'Compare repositories': 'Comparer des dépôts',
  'Saved': 'Enregistrés',
  'Planning progress': 'Avancement du plan',
  '{n} areas': '{n} domaines',
  'About, licences and limits': 'À propos, licences et limites',
  'This install': 'Cette installation',
  'Data': 'Données',
  'Bundle': 'Paquet',
  'Offline': 'Hors ligne',
  'Storage': 'Stockage',
  'Last change': 'Dernière modification',
  'works with no network; the bundle ships inside the app': 'fonctionne sans réseau ; le paquet est livré dans l’application',
  'saved rows and plan progress stay on this device': 'les lignes enregistrées et l’avancement du plan restent sur cet appareil',
  'reading the build stamp…': 'lecture de l’empreinte de compilation…',
  'nothing saved yet': 'rien d’enregistré pour le moment',
  'not being saved': 'non enregistré',
  'this browser refused storage — private mode, or the quota is full': 'ce navigateur a refusé le stockage — mode privé, ou quota plein',
  'Install app': 'Installer l’application',
  'Import plan': 'Importer un plan',
  'Language': 'Langue',

  // messages
  'Link copied': 'Lien copié',
  'Could not copy — select the address bar instead': 'Copie impossible — sélectionnez la barre d’adresse',
  'Saved to this device': 'Enregistré sur cet appareil',
  'Removed from saved': 'Retiré des enregistrés',
  'Plan exported': 'Plan exporté',
  'Plan imported': 'Plan importé',
  'That file is not a plan this app understands': 'Ce fichier n’est pas un plan que cette application comprend',
  'Plan reset': 'Plan réinitialisé',
  'The catalogue could not load.': 'Le catalogue n’a pas pu être chargé.',
  'Switch theme': 'Changer de thème',
  'Switch to {next}': 'Passer à {next}',
  'theme:system': 'système',
  'theme:light': 'clair',
  'theme:dark': 'sombre',
  '{p} of {c} permissive': '{p} sur {c} permissives',
  '{n} archived': '{n} archivés',
  '{n} role': '{n} rôle',
  'Done': 'Fait',
  'Skipped': 'Écarté',
  'Open': 'Ouvert',
  ' · conditional': ' · conditionnel',
  "Menus, buttons and messages translate. Repository names, descriptions and the catalogue’s own notes stay in the language they were written in.":
    'Les menus, boutons et messages sont traduits. Les noms de dépôts, les descriptions et les notes du catalogue restent dans la langue où ils ont été écrits.',
  'Roles ({n})': 'Rôles ({n})',
  'Areas ({n})': 'Domaines ({n})',
  'Run audit': 'Lancer l’audit',
  'Clear': 'Effacer',
  'Coverage': 'Couverture',
  'Domain': 'Domaine',
  'Opener': 'Ouverture',
  '{n} answer · verified {date}': '{n} réponse · vérifié le {date}',
  'Added to compare': 'Ajouté à la comparaison',
  'Four is the limit — remove one first': 'Quatre est la limite — retirez-en un d’abord',
  'Selection cleared': 'Sélection effacée',
  'Installing…': 'Installation…',
  'Install dismissed': 'Installation annulée',
  'Use your browser menu → “Add to Home screen”': 'Utilisez le menu du navigateur → « Ajouter à l’écran d’accueil »',
  'Copy failed — the address bar has the link': 'Copie impossible — le lien est dans la barre d’adresse',
  'That file has no plan in it': 'Ce fichier ne contient aucun plan',
  'Could not read that file': 'Lecture du fichier impossible',
  'Following the system theme': 'Suit le thème du système',
  'Light theme': 'Thème clair',
  'Dark theme': 'Thème sombre',
  'if this is the first run, open the app once online.': 's’il s’agit du premier lancement, ouvrez l’application une fois en ligne.',
  'Try again': 'Réessayer',
  'Language set to {name}': 'Langue : {name}',
};

const ES = {
  'Skip to content': 'Ir al contenido',
  'Search the catalogue': 'Buscar en el catálogo',
  'Colour theme': 'Tema de color',
  'Colour theme: system': 'Tema: sistema',
  'Colour theme: light': 'Tema: claro',
  'Colour theme: dark': 'Tema: oscuro',
  Search: 'Buscar',
  Packs: 'Packs',
  Roles: 'Roles',
  Plan: 'Plan',
  More: 'Más',
  'A new version is ready.': 'Hay una nueva versión lista.',
  Reload: 'Recargar',
  'Loading the catalogue…': 'Cargando el catálogo…',
  'Reading the offline bundle.': 'Leyendo el paquete sin conexión.',
  'Main': 'Principal',

  'Offline catalogue': 'Catálogo sin conexión',
  'Find the {word}': 'Encuentra el {word}',
  'repository': 'repositorio',
  'to open': 'que abrir',
  'Ask in your own words. The ranking is the same one the command line uses — same data, same date, {n} repositories.':
    'Pregunta con tus propias palabras. La clasificación es la misma que usa la línea de comandos: mismos datos, misma fecha, {n} repositorios.',
  'e.g. load testing a checkout flow': 'p. ej. probar la carga de un proceso de compra',
  '{n} repos · verified {date}': '{n} repos · verificado el {date}',
  'Clear search': 'Borrar la búsqueda',
  'Filters': 'Filtros',
  'Any licence': 'Cualquier licencia',
  'Permissive only': 'Solo permisivas',
  'Agent skills': 'Habilidades de agente',
  'Active only': 'Solo activos',
  'repositories': 'repositorios',
  'roles': 'roles',
  'plan areas': 'áreas del plan',
  'packs': 'packs',
  'What this is.': 'Qué es esto.',
  'A curated, dated catalogue — not a search engine over GitHub. It knows {n} repositories and says so when the answer is not one of them.':
    'Un catálogo curado y fechado, no un buscador de GitHub. Conoce {n} repositorios y lo dice cuando la respuesta no está entre ellos.',
  'Nothing in the catalogue answers that.': 'Nada en el catálogo responde a eso.',
  'That is a real answer, not an error: {n} curated rows, twenty per domain. Try a broader phrase, or browse the packs.':
    'Es una respuesta real, no un error: {n} filas curadas, veinte por dominio. Prueba una frase más amplia o recorre los packs.',
  '{n} answers · verified {date}': '{n} respuestas · verificado el {date}',
  'because:': 'porque:',
  'pack-level match, no repository names your words': 'coincidencia a nivel de pack, ningún repositorio nombra tus palabras',
  'A listing is not an endorsement. Nothing here was executed. Read the licence before copying code.':
    'Una ficha no es una recomendación. Nada de esto se ha ejecutado. Lee la licencia antes de copiar código.',
  'Save': 'Guardar',
  'Saved': 'Guardado',
  'Remove from saved': 'Quitar de guardados',
  'Compare': 'Comparar',
  'In compare': 'En la comparación',
  'Add to compare': 'Añadir a la comparación',
  'Remove from compare': 'Quitar de la comparación',

  'Capability packs': 'Packs de capacidades',
  '{n} packs, twenty rows each: rows 1–5 are hand-picked entry points, the rest follow the automated signal. Every pack names its own gaps.':
    '{n} packs de veinte filas: las filas 1 a 5 son puntos de entrada elegidos a mano, el resto sigue la señal automática. Cada pack nombra sus propias carencias.',
  'No pack {code}.': 'No existe el pack {code}.',
  'Open Packs to see the list.': 'Abre Packs para ver la lista.',
  'All packs': 'Todos los packs',
  '{n} rows': '{n} filas',
  '{n}% permissive': '{n} % permisivas',
  '{n} roles': '{n} roles',
  'Each role has a primary pack and an adjacent one at the boundary it shares with another discipline. Tap a role for its twenty, then read the adjacent pack.':
    'Cada rol tiene un pack principal y otro adyacente en la frontera que comparte con otra disciplina. Toca un rol para ver sus veinte filas y luego el pack adyacente.',
  'Unknown role {id}.': 'Rol desconocido {id}.',
  'Open Roles to see the list.': 'Abre Roles para ver la lista.',
  'All roles': 'Todos los roles',
  'Primary pack — {code}': 'Pack principal — {code}',
  'Adjacent pack — {code}': 'Pack adyacente — {code}',
  'Where this role meets the next discipline. Read these when the work crosses the boundary.':
    'Donde este rol se encuentra con la siguiente disciplina. Léelo cuando el trabajo cruza la frontera.',

  'Search back': 'Búsqueda',
  'No row called “{slug}”.': 'Ninguna fila llamada «{slug}».',
  'Rows are addressed by their owner/name slug, for example gatling/gatling. Search for it instead.':
    'Las filas se direccionan por su identificador propietario/nombre, por ejemplo gatling/gatling. Búscala en su lugar.',
  ' — no push in the last year': ' — sin commits en el último año',
  ' — read-only, kept for the record': ' — solo lectura, conservado como registro',
  'Repository': 'Repositorio',
  'Type': 'Tipo',
  'Licence': 'Licencia',
  'State': 'Estado',
  'Quality': 'Calidad',
  'Verified': 'Verificado',
  'none detected': 'ninguna detectada',
  "the catalogue's own signal, not a review": 'la señal propia del catálogo, no una reseña',
  '{n} days ago': 'hace {n} días',
  '{n} day ago': 'hace {n} día',
  'Open on GitHub ↗': 'Abrir en GitHub ↗',
  'Copy link': 'Copiar enlace',
  'What the catalogue says it is': 'Lo que el catálogo dice que es',
  'Planning areas it can serve ({n})': 'Áreas de planificación que puede cubrir ({n})',
  'Something wrong with this row?': '¿Algo incorrecto en esta fila?',
  'Verified is not infallible: licences change, repositories move, and a row can be the wrong fit for the words that found it. The issue this opens carries the slug and the date, so nobody has to guess which row you mean.':
    'Verificado no es infalible: las licencias cambian, los repositorios se mueven y una fila puede no encajar con las palabras que la encontraron. El issue que se abre lleva el identificador y la fecha, para que nadie tenga que adivinar a qué fila te refieres.',
  'Report this row': 'Informar de esta fila',

  'The 72 areas from the App Planning Master System, offline. Mark each one done or deliberately skipped — a written skip is a decision, an untouched row is a default.':
    'Las 72 áreas del App Planning Master System, sin conexión. Marca cada una como hecha o descartada a propósito: un descarte escrito es una decisión, una fila intacta es un descuido.',
  '{pct}% decided': '{pct} % decididas',
  '{n} of {m} decided': '{n} de {m} decididas',
  '{done} done · {skipped} skipped · {open} untouched': '{done} hechas · {skipped} descartadas · {open} intactas',
  '✓ Done': '✓ Hecha',
  '⊘ Skipped': '⊘ Descartada',
  '○ Open': '○ Abierta',
  'Cycle status for {title}, currently {status}': 'Cambiar el estado de {title}, ahora {status}',
  'Click to cycle: open → done → skipped': 'Haz clic para alternar: abierta → hecha → descartada',
  'Export plan': 'Exportar plan',
  'Reset plan': 'Reiniciar plan',
  'Unknown area {id}.': 'Área desconocida {id}.',
  'Open Plan to see the list.': 'Abre Plan para ver la lista.',
  'Layer {n}': 'Capa {n}',
  'always required': 'siempre necesario',
  'conditional — {trigger}': 'condicional — {trigger}',
  'trigger-based': 'según el caso',
  'Accountable': 'Responsable',
  'Consulted': 'Consultados',
  'Pack': 'Pack',
  'Status: {state} — tap to change': 'Estado: {state} — toca para cambiar',
  'done': 'hecha',
  'skipped': 'descartada',
  'untouched': 'intacta',
  'Purpose': 'Propósito',
  'Requirement': 'Requisito',
  'Options': 'Opciones',
  'Depends on': 'Depende de',
  'Risks': 'Riesgos',
  'Evidence': 'Evidencia',
  'Acceptance': 'Criterios de aceptación',
  'Lifecycle': 'Ciclo de vida',
  'Source: app-planning/MASTER.md · nine fields per area.': 'Fuente: app-planning/MASTER.md · nueve campos por área.',

  'Everything else: coverage audit, comparison, saved rows, and what this app does not know.':
    'Todo lo demás: auditoría de cobertura, comparación, filas guardadas y lo que esta app no sabe.',
  'Capability audit': 'Auditoría de capacidades',
  'coverage': 'cobertura',
  'Compare repositories': 'Comparar repositorios',
  'Saved': 'Guardados',
  'Planning progress': 'Progreso del plan',
  '{n} areas': '{n} áreas',
  'About, licences and limits': 'Acerca de, licencias y límites',
  'This install': 'Esta instalación',
  'Data': 'Datos',
  'Bundle': 'Paquete',
  'Offline': 'Sin conexión',
  'Storage': 'Almacenamiento',
  'Last change': 'Último cambio',
  'works with no network; the bundle ships inside the app': 'funciona sin red; el paquete viaja dentro de la app',
  'saved rows and plan progress stay on this device': 'las filas guardadas y el progreso del plan se quedan en este dispositivo',
  'reading the build stamp…': 'leyendo la marca de compilación…',
  'nothing saved yet': 'nada guardado todavía',
  'not being saved': 'no se está guardando',
  'this browser refused storage — private mode, or the quota is full': 'este navegador rechazó el almacenamiento: modo privado o cuota llena',
  'Install app': 'Instalar la app',
  'Import plan': 'Importar plan',
  'Language': 'Idioma',

  'Link copied': 'Enlace copiado',
  'Could not copy — select the address bar instead': 'No se pudo copiar: selecciona la barra de direcciones',
  'Saved to this device': 'Guardado en este dispositivo',
  'Removed from saved': 'Quitado de guardados',
  'Plan exported': 'Plan exportado',
  'Plan imported': 'Plan importado',
  'That file is not a plan this app understands': 'Ese archivo no es un plan que esta app entienda',
  'Plan reset': 'Plan reiniciado',
  'The catalogue could not load.': 'El catálogo no se pudo cargar.',
  'Switch theme': 'Cambiar de tema',
  'Switch to {next}': 'Cambiar a {next}',
  'theme:system': 'sistema',
  'theme:light': 'claro',
  'theme:dark': 'oscuro',
  '{p} of {c} permissive': '{p} de {c} permisivas',
  '{n} archived': '{n} archivados',
  '{n} role': '{n} rol',
  'Done': 'Hecha',
  'Skipped': 'Descartada',
  'Open': 'Abierta',
  ' · conditional': ' · condicional',
  "Menus, buttons and messages translate. Repository names, descriptions and the catalogue’s own notes stay in the language they were written in.":
    'Los menús, botones y mensajes se traducen. Los nombres de repositorios, las descripciones y las notas del catálogo se quedan en el idioma en que se escribieron.',
  'Roles ({n})': 'Roles ({n})',
  'Areas ({n})': 'Áreas ({n})',
  'Run audit': 'Ejecutar auditoría',
  'Clear': 'Limpiar',
  'Coverage': 'Cobertura',
  'Domain': 'Dominio',
  'Opener': 'Apertura',
  '{n} answer · verified {date}': '{n} respuesta · verificado el {date}',
  'Added to compare': 'Añadido a la comparación',
  'Four is the limit — remove one first': 'Cuatro es el límite: quita uno primero',
  'Selection cleared': 'Selección borrada',
  'Installing…': 'Instalando…',
  'Install dismissed': 'Instalación descartada',
  'Use your browser menu → “Add to Home screen”': 'Usa el menú del navegador → «Añadir a pantalla de inicio»',
  'Copy failed — the address bar has the link': 'No se pudo copiar: el enlace está en la barra de direcciones',
  'That file has no plan in it': 'Ese archivo no contiene ningún plan',
  'Could not read that file': 'No se pudo leer ese archivo',
  'Following the system theme': 'Siguiendo el tema del sistema',
  'Light theme': 'Tema claro',
  'Dark theme': 'Tema oscuro',
  'if this is the first run, open the app once online.': 'si es la primera vez, abre la app una vez con conexión.',
  'Try again': 'Reintentar',
  'Language set to {name}': 'Idioma: {name}',
};

// English needs only the keys that are not themselves English words.
export const DICTS = {
  en: { 'theme:system': 'system', 'theme:light': 'light', 'theme:dark': 'dark' },
  fr: FR,
  es: ES,
};

let lang = 'en';

/** Every key the interface has actually asked for, so tests can prove both dictionaries cover it. */
export const requested = new Set();

export function resolveLang(choice) {
  if (choice === 'fr' || choice === 'es' || choice === 'en') return choice;
  const nav = (typeof navigator !== 'undefined' && (navigator.languages?.[0] || navigator.language)) || 'en';
  const base = String(nav).toLowerCase().split('-')[0];
  return base === 'fr' ? 'fr' : base === 'es' ? 'es' : 'en';
}

export function getLang() { return lang; }

export function setLang(choice) {
  lang = resolveLang(choice);
  if (typeof document !== 'undefined') {
    document.documentElement.setAttribute('lang', lang);
    document.documentElement.setAttribute('data-lang', lang);
  }
  return lang;
}

/** Translate one English string. Unknown strings and unknown languages return the English. */
export function t(source, vars) {
  requested.add(source);
  const table = DICTS[lang] || {};
  let out = Object.prototype.hasOwnProperty.call(table, source) ? table[source] : source;
  if (vars) {
    out = out.replace(/\{(\w+)\}/g, (match, name) => (Object.prototype.hasOwnProperty.call(vars, name) ? String(vars[name]) : match));
  }
  return out;
}

/** Apply the static markup's `data-i18n*` attributes. Runs on boot and after a language change. */
export function applyStaticStrings(root = document) {
  if (!root || typeof root.querySelectorAll !== 'function') return;
  root.querySelectorAll('[data-i18n]').forEach((el) => {
    const key = el.dataset.i18n;
    if (key) el.textContent = t(key);
  });
  root.querySelectorAll('[data-i18n-label]').forEach((el) => {
    const key = el.dataset.i18nLabel;
    if (key) el.setAttribute('aria-label', t(key));
  });
  root.querySelectorAll('[data-i18n-title]').forEach((el) => {
    const key = el.dataset.i18nTitle;
    if (key) el.setAttribute('title', t(key));
  });
}

/** A locale-aware date for the catalogue's `YYYY-MM-DD`, falling back to the raw string. */
export function formatDate(iso) {
  if (!iso || !/^\d{4}-\d{2}-\d{2}$/.test(iso)) return iso || '';
  try {
    return new Intl.DateTimeFormat(lang, { year: 'numeric', month: 'short', day: 'numeric' }).format(new Date(`${iso}T00:00:00Z`));
  } catch { return iso; }
}
