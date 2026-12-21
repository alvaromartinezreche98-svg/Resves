<?php
/**
 * Resvés Cowork theme.
 *
 * Start here: README.md. Content model: ACF (acf-json/), Site settings per language (resves_opt()),
 * templates in templates/, sections in template-parts/. Generated files say so in their header.
 *
 * @package resves
 */

defined( 'ABSPATH' ) || exit;

define( 'RESVES_VERSION', '1.0.0' );

require_once __DIR__ . '/inc/helpers.php';
require_once __DIR__ . '/inc/render.php';
require_once __DIR__ . '/inc/setup.php';
require_once __DIR__ . '/inc/acf.php';
require_once __DIR__ . '/inc/assets.php';
require_once __DIR__ . '/inc/seo.php';
require_once __DIR__ . '/inc/integrations.php';
require_once __DIR__ . '/inc/leads.php';
require_once __DIR__ . '/inc/blog.php';

if ( defined( 'WP_CLI' ) && WP_CLI ) {
	require_once __DIR__ . '/inc/seed.php';
}
