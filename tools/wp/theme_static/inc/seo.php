<?php
/**
 * <title>, meta description, canonical, hreflang, Open Graph, robots, JSON-LD — from each page's SEO tab.
 * When Yoast SEO or Rank Math is active, the theme leaves title / description / canonical / OG to the plugin and keeps
 * hreflang and its own JSON-LD (LocalBusiness, FAQ, breadcrumbs).
 *
 * @package resves
 */

defined( 'ABSPATH' ) || exit;

function resves_seo_plugin() {
	return defined( 'WPSEO_VERSION' ) || defined( 'RANK_MATH_VERSION' );
}

/** SEO field of the page shown (blog posts fall back to their title / excerpt). */
function resves_seo( $name ) {
	$id = get_queried_object_id();
	$v  = $id && function_exists( 'get_field' ) ? get_field( $name, $id ) : '';
	if ( '' !== (string) ( is_array( $v ) ? 'x' : $v ) ) {
		return $v;
	}
	if ( is_singular( 'post' ) ) {
		if ( 'seo_title' === $name ) {
			return get_the_title( $id ) . ' | Resvés Cowork';
		}
		if ( 'seo_description' === $name ) {
			return wp_strip_all_tags( get_the_excerpt( $id ) );
		}
	}
	return '';
}

/* <title>: the page's SEO title (WordPress prints the tag; an SEO plugin overrides this). */
add_filter(
	'pre_get_document_title',
	function ( $title ) {
		if ( resves_seo_plugin() ) {
			return $title;
		}
		$t = (string) resves_seo( 'seo_title' );
		return '' !== $t ? $t : $title;
	},
	20
);

function resves_canonical() {
	if ( is_front_page() ) {
		return resves_url( 'home' );
	}
	if ( is_home() ) {
		return resves_url( 'blog' );
	}
	return is_singular() ? get_permalink() : home_url( add_query_arg( array() ) );
}

add_action(
	'wp_head',
	function () {
		$out   = array();
		$lang  = resves_lang();
		$title = (string) resves_seo( 'seo_title' );
		if ( ! resves_seo_plugin() ) {
			if ( $d = resves_seo( 'seo_description' ) ) { // phpcs:ignore Generic.CodeAnalysis.AssignmentInCondition
				$out[] = '<meta name="description" content="' . esc_attr( $d ) . '">';
			}
		}
		$base  = get_template_directory_uri() . '/static/img/favicon/';
		$out[] = '<link rel="icon" href="' . esc_url( $base . 'favicon-32x32.png' ) . '" sizes="32x32" type="image/png">';
		$out[] = '<link rel="icon" href="' . esc_url( $base . 'favicon-192x192.png' ) . '" sizes="192x192" type="image/png">';
		$out[] = '<link rel="apple-touch-icon" href="' . esc_url( $base . 'favicon-180x180.png' ) . '">';
		$canonical = resves_canonical();
		if ( ! resves_seo_plugin() ) {
			$out[] = '<link rel="canonical" href="' . esc_url( $canonical ) . '">';
		}
		$en = resves_translation_url( 'en' );
		$pt = resves_translation_url( 'pt' );
		if ( ! is_404() ) {
			$out[] = '<link rel="alternate" hreflang="en" href="' . esc_url( $en ) . '">';
			$out[] = '<link rel="alternate" hreflang="pt-PT" href="' . esc_url( $pt ) . '">';
			$out[] = '<link rel="alternate" hreflang="x-default" href="' . esc_url( $en ) . '">';
		}
		if ( ! resves_seo_plugin() ) {
			$og_t  = (string) resves_seo( 'og_title' );
			$og_d  = (string) resves_seo( 'og_description' );
			$out[] = '<meta property="og:title" content="' . esc_attr( $og_t ? $og_t : ( $title ? $title : wp_get_document_title() ) ) . '">';
			$out[] = '<meta property="og:description" content="' . esc_attr( $og_d ? $og_d : (string) resves_seo( 'seo_description' ) ) . '">';
			$out[] = '<meta property="og:locale" content="' . ( 'en' === $lang ? 'en_GB' : 'pt_PT' ) . '">';
			$out[] = '<meta property="og:locale:alternate" content="' . ( 'en' === $lang ? 'pt_PT' : 'en_GB' ) . '">';
			$out[] = '<meta property="og:type" content="' . ( is_singular( 'post' ) ? 'article' : 'website' ) . '">';
			$out[] = '<meta property="og:site_name" content="Resvés Cowork">';
			$out[] = '<meta property="og:url" content="' . esc_url( $canonical ) . '">';
			$img   = resves_seo( 'og_image' );
			$img   = $img ? $img : ( is_singular( 'post' ) ? get_post_thumbnail_id() : 0 );
			$id    = resves_media_id( $img );
			$src   = $id ? wp_get_attachment_image_src( $id, 'full' ) : false;
			if ( $src ) {
				$out[] = '<meta property="og:image" content="' . esc_url( $src[0] ) . '">';
				$out[] = '<meta property="og:image:width" content="' . (int) $src[1] . '">';
				$out[] = '<meta property="og:image:height" content="' . (int) $src[2] . '">';
				$alt   = (string) resves_seo( 'og_image_alt' );
				if ( $alt ) {
					$out[] = '<meta property="og:image:alt" content="' . esc_attr( $alt ) . '">';
				}
			}
			$out[] = '<meta name="twitter:card" content="summary_large_image">';
			$robots = (string) resves_seo( 'robots' );
			if ( ! get_option( 'blog_public' ) ) {
				$robots = 'noindex, nofollow';
			}
			$out[] = '<meta name="robots" content="' . esc_attr( $robots ? $robots : 'index, follow, max-image-preview:large' ) . '">';
		}
		$out[] = '<meta name="theme-color" content="#F8F3EF">';
		echo implode( "\n", $out ) . "\n"; // phpcs:ignore WordPress.Security.EscapeOutput -- escaped above.

		// JSON-LD: the page's own list (SEO tab → Structured data).
		$schema = (string) resves_seo( 'schema' );
		$data   = $schema ? json_decode( $schema, true ) : null;
		if ( is_array( $data ) ) {
			$data = isset( $data['@context'] ) ? array( $data ) : $data;
			foreach ( $data as $obj ) {
				echo '<script type="application/ld+json">' . wp_json_encode( $obj, JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE | JSON_HEX_TAG ) . '</script>' . "\n"; // phpcs:ignore WordPress.Security.EscapeOutput
			}
		}
	},
	1
);
