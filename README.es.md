# La Página de enlaces de Jens Kemna

Una skill para Claude que construye tu propia página de enlaces (el "enlace en la bio", como Linktree) en tu propio dominio. Sin suscripción, sin el logo de otra empresa y con las visitas en tu propia web.

## Qué obtienes

- Una página con tu foto arriba, tu nombre, una frase sobre lo que haces y tus enlaces como botones.
- Tus redes sociales como iconos y un botón para compartir.
- Una tarjeta para compartir: la imagen que muestran WhatsApp, iMessage, LinkedIn y Facebook cuando alguien comparte tu enlace.
- Rápida y sin cookies: un solo archivo, con sus propias tipografías y sin scripts de medición.

## Qué necesitas

- Claude (la app o Claude Code) con esta skill instalada.
- Un dominio con hosting (casi cualquier hosting sirve).
- Python 3.9 o posterior con Pillow, un paquete que trabaja con fotos. Claude mira si ya lo tienes y, si le das permiso, lo instala en un entorno propio dentro de la carpeta de tu proyecto.
- Una foto tuya (jpg, png o webp) y la lista de tus enlaces.

## Instalación

- **En Claude Code** (también en la app de Claude para ordenador, en Code): descomprime el zip en `~/.claude/skills/`, de modo que exista `~/.claude/skills/linkpagina/SKILL.md`. Es una carpeta oculta dentro de tu carpeta personal; si no la encuentras, pide a Claude que descomprima el zip allí. Después empieza una conversación nueva y escribe `/linkpagina`.
- **En la app normal de Claude o en claude.ai:** sube el zip en Ajustes, Capacidades, Skills. Allí solo se puede construir la página si la ejecución de código está activada y Claude puede usar un paquete para fotos. En Claude Code es más fácil, porque tus fotos y tu página están en una carpeta de tu ordenador.

Lo que escribes y las fotos que Claude mira van a Anthropic, el creador de Claude, no a Praktijkwerkbank ni a Jens Kemna.

## Cómo se usa

Dile a Claude: "Hazme una página de enlaces". Claude te pregunta lo que necesita, construye la página, te la enseña y te ayuda a ponerla en tu web. Para cambiar un enlace más adelante, pídeselo a Claude: "Añade este enlace a mi página de enlaces".

Las instrucciones internas de la skill están en neerlandés. Claude las lee y habla contigo en español; la página sale en español si se lo pides.

## Licencia

Textos CC BY 4.0, código MIT. Úsala, compártela y adáptala como quieras, siempre que se mantengan el nombre (Jens Kemna, Praktijkwerkbank) y el enlace a praktijkwerkbank.nl, e indiques lo que cambiaste. Tal cual: ver `BOUWPAKKET.md`. Mira `LICENSE`.

No es un producto de Linktree y no usa código, diseño ni imágenes de Linktree.
