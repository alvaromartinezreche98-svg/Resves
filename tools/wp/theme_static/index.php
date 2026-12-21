<?php
/**
 * Fallback template. Every real page has its own template (templates/, home.php, single.php, 404.php);
 * topic and date archives go to the blog, anything else is a 404.
 *
 * @package resves
 */

defined( 'ABSPATH' ) || exit;

if ( is_archive() || is_search() ) {
	wp_safe_redirect( resves_url( 'blog' ), 302 );
	exit;
}
require __DIR__ . '/404.php';
