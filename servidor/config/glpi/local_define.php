<?php
// Cajubyte: permite que os avisos (webhooks) do GLPI cheguem ao n8n, que está na rede interna do Docker.
// Mantém os padrões do GLPI (Agent e Auth) e acrescenta só o Webhook.
define('GLPI_SERVERSIDE_URL_ALLOWED_PRIVATE_NETWORKS_CONTEXTS', ['Agent', 'Auth', 'Webhook']);
