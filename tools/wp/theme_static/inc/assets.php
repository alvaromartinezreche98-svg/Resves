<?php
/**
 * Styles and scripts of the static build (static/), loaded per page as the page template asks.
 *
 * @package resves
 */

defined( 'ABSPATH' ) || exit;

/** Asset version: the theme version + the file time, so caches update on deploy. */
function resves_ver( $rel ) {
	$f = get_template_directory() . '/static' . $rel;
	return RESVES_VERSION . '.' . ( file_exists( $f ) ? filemtime( $f ) : '0' );
}

add_action(
	'wp_enqueue_scripts',
	function () {
		$p = resves_page_args();
		wp_enqueue_style( 'resves', resves_asset( '/assets/app.css' ), array(), resves_ver( '/assets/app.css' ) );
		wp_enqueue_script( 'resves-track', resves_asset( '/assets/track.js' ), array(), resves_ver( '/assets/track.js' ), array( 'strategy' => 'defer', 'in_footer' => false ) );
		$scripts = $p['scripts'] ?? array( '/design-system/components.js', '/assets/landing.js' );
		foreach ( $scripts as $src ) {
			$handle = 'resves-' . sanitize_title( basename( $src, '.js' ) );
			wp_enqueue_script( $handle, resves_asset( $src ), array(), resves_ver( $src ), array( 'strategy' => 'defer', 'in_footer' => true ) );
		}
	}
);

/** An inline script of the static build (static/inline/<name>). */
function resves_inline_js( $name ) {
	$f = get_template_directory() . '/static/inline/' . basename( $name );
	if ( file_exists( $f ) ) {
		echo '<script>' . file_get_contents( $f ) . '</script>' . "\n"; // phpcs:ignore WordPress.Security.EscapeOutput, WordPress.WP.AlternativeFunctions
	}
}

/* Head: where the theme files live (landing.js reads it), then the page's first-paint scripts. */
add_action(
	'wp_head',
	function () {
		echo '<script>window.resvesBase=' . wp_json_encode( get_template_directory_uri() . '/static' ) . ';</script>' . "\n"; // phpcs:ignore WordPress.Security.EscapeOutput
		foreach ( resves_page_args()['head_js'] ?? array() as $name ) {
			resves_inline_js( $name );
		}
	},
	20
);

/* End of the page: the inline scripts after the deferred files, in the static build's order. */
add_action(
	'wp_footer',
	function () {
		foreach ( resves_page_args()['tail_js'] ?? array() as $name ) {
			resves_inline_js( $name );
		}
	},
	21
);

/**
 * Preload the first picture of the page: the first hero clip's poster when the page has a hero film,
 * else the image the static build preloaded.
 */
function resves_preload_image( $p ) {
	$slides = resves_fields()['hero_slides'] ?? array();
	$first  = is_array( $slides ) && $slides ? resves_file_url( $slides[0]['poster'] ?? '' ) : '';
	$urls   = $first ? array( $first ) : array_map( 'resves_asset', (array) ( $p['preload'] ?? array() ) );
	foreach ( $urls as $u ) {
		echo '<link rel="preload" as="image" href="' . esc_url( $u ) . '">' . "\n";
	}
}
