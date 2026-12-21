<?php
/**
 * Resvés — languages, translated UI strings, page links, Site settings.
 *
 * Works with Polylang (recommended) and without it (then everything is English).
 *
 * @package resves
 */

defined( 'ABSPATH' ) || exit;

/** Languages that get their own copy of Site settings: code => label. */
function resves_langs() {
	return array(
		'en' => 'English',
		'pt' => 'Português',
	);
}

/** Current language code: 'en' or 'pt'. */
function resves_lang() {
	$lang = function_exists( 'pll_current_language' ) ? pll_current_language( 'slug' ) : '';
	return array_key_exists( (string) $lang, resves_langs() ) ? $lang : 'en';
}

/**
 * A Site settings value in the current language, falling back to English when the PT copy is empty.
 * Usage: echo esc_html( resves_opt( 'phone' ) );
 */
function resves_opt( $name, $lang = null ) {
	if ( ! function_exists( 'get_field' ) ) {
		return null;
	}
	static $cache = array();
	$lang = $lang ? $lang : resves_lang();
	$k    = $lang . '|' . $name;
	if ( ! array_key_exists( $k, $cache ) ) {
		$value = get_field( $name, 'resves_' . $lang );
		if ( ( null === $value || '' === $value || array() === $value || false === $value ) && 'en' !== $lang ) {
			$value = get_field( $name, 'resves_en' );
		}
		$cache[ $k ] = $value;
	}
	return $cache[ $k ];
}

/**
 * UI string in the current language. English is the source; Portuguese comes from Polylang's string translations
 * (Languages → Translations, group “Resvés”) when someone edited it there, else from inc/strings.php.
 * $context separates the same English used with two different Portuguese texts.
 */
function resves_t( $en, $context = '' ) {
	if ( 'en' === resves_lang() ) {
		return $en;
	}
	static $strings = null;
	if ( null === $strings ) {
		$strings = include get_template_directory() . '/inc/strings.php';
	}
	$default = $strings[ $context ? $context . "\x04" . $en : $en ] ?? ( $strings[ $en ] ?? $en );
	if ( function_exists( 'pll__' ) && ! $context ) {
		$edited = pll__( $en );
		if ( $edited !== $en ) {
			return $edited;
		}
	}
	return apply_filters( 'resves_t', $default, $en, $context );
}

/* Register the UI strings with Polylang so the team can change them without a developer. */
add_action(
	'init',
	function () {
		if ( ! function_exists( 'pll_register_string' ) || ! is_admin() ) {
			return;
		}
		$strings = include get_template_directory() . '/inc/strings.php';
		foreach ( array_keys( $strings ) as $en ) {
			if ( false === strpos( $en, "\x04" ) ) {
				pll_register_string( 'resves-' . md5( $en ), $en, 'Resvés', strlen( $en ) > 60 );
			}
		}
	}
);

/* -------------------------------------------------------------------------- pages */

/** Page keys of the site, with the static paths (used when a page has not been created yet). */
function resves_page_paths() {
	return array(
		'home'            => array( '/', '/pt/' ),
		'private-offices' => array( '/private-offices/', '/pt/escritorios-privados/' ),
		'the-space'       => array( '/the-space/', '/pt/o-espaco/' ),
		'membership'      => array( '/membership/', '/pt/planos/' ),
		'about'           => array( '/about/', '/pt/sobre-nos/' ),
		'contact'         => array( '/contact/', '/pt/contacto/' ),
		'privacy-policy'  => array( '/privacy-policy/', '/pt/politica-de-privacidade/' ),
		'thank-you-quote' => array( '/thank-you/quote/', '/pt/obrigado/proposta/' ),
		'thank-you-visit' => array( '/thank-you/visit/', '/pt/obrigado/visita/' ),
		'blog'            => array( '/blog/', '/pt/blog/' ),
	);
}

/** WordPress page ID for a page key in a language (0 when missing). */
function resves_page_id( $key, $lang = null ) {
	$lang = $lang ? $lang : resves_lang();
	static $cache = array();
	if ( isset( $cache[ $key . $lang ] ) ) {
		return $cache[ $key . $lang ];
	}
	$id = 0;
	if ( 'home' === $key ) {
		$id = (int) get_option( 'page_on_front' );
	} elseif ( 'blog' === $key ) {
		$id = (int) get_option( 'page_for_posts' );
	} else {
		$ids = get_posts(
			array(
				'post_type'        => 'page',
				'post_status'      => 'publish',
				'meta_key'         => '_wp_page_template', // phpcs:ignore WordPress.DB.SlowDBQuery
				'meta_value'       => 'templates/' . $key . '.php', // phpcs:ignore WordPress.DB.SlowDBQuery
				'fields'           => 'ids',
				'numberposts'      => 1,
				'lang'             => 'en',
				'suppress_filters' => false,
			)
		);
		$id  = $ids ? (int) $ids[0] : 0;
	}
	if ( $id && function_exists( 'pll_get_post' ) ) {
		$t  = pll_get_post( $id, $lang );
		$id = $t ? (int) $t : ( 'en' === $lang ? $id : 0 );
	}
	$cache[ $key . $lang ] = $id;
	return $id;
}

/** URL of a page of the site in the current (or given) language. */
function resves_url( $key, $lang = null ) {
	$lang = $lang ? $lang : resves_lang();
	if ( 'home' === $key && function_exists( 'pll_home_url' ) ) {
		return pll_home_url( $lang );
	}
	$id = resves_page_id( $key, $lang );
	if ( $id ) {
		return get_permalink( $id );
	}
	$paths = resves_page_paths();
	return home_url( $paths[ $key ][ 'en' === $lang ? 0 : 1 ] ?? '/' );
}

/** Key of the page being shown (home, private-offices, … blog). */
function resves_current_key() {
	if ( is_front_page() ) {
		return 'home';
	}
	if ( is_home() || is_singular( 'post' ) || is_category() || is_tag() || is_author() || is_date() ) {
		return 'blog';
	}
	if ( is_page() ) {
		$tpl = (string) get_page_template_slug( get_queried_object_id() );
		if ( preg_match( '#^templates/([a-z0-9-]+)\.php$#', $tpl, $m ) ) {
			return $m[1];
		}
	}
	return '';
}

/** aria-current="page" on the menu link of the page being shown. */
function resves_current_attr( $key ) {
	if ( resves_current_key() === $key ) {
		echo ' aria-current="page"';
	}
}

/** URL of the page being shown in another language (its translation, or that language's home page). */
function resves_translation_url( $lang ) {
	if ( function_exists( 'pll_the_languages' ) ) {
		$langs = pll_the_languages( array( 'raw' => 1, 'hide_if_no_translation' => 0 ) );
		if ( isset( $langs[ $lang ]['url'] ) ) {
			return $langs[ $lang ]['url'];
		}
	}
	$key = resves_current_key();
	return $key ? resves_url( $key, $lang ) : home_url( '/' );
}

/** EN | PT switch (twin: spec_shared.LangSwitch.render). */
function resves_lang_switch() {
	$en = esc_url( resves_translation_url( 'en' ) );
	$pt = esc_url( resves_translation_url( 'pt' ) );
	if ( 'en' === resves_lang() ) {
		echo '<a href="' . $en . '" lang="en" aria-current="true">EN</a><a href="' . $pt . '" lang="pt-PT" hreflang="pt-PT">PT</a>'; // phpcs:ignore WordPress.Security.EscapeOutput
	} else {
		echo '<a href="' . $en . '" lang="en" hreflang="en">EN</a><a href="' . $pt . '" lang="pt-PT" aria-current="true">PT</a>'; // phpcs:ignore WordPress.Security.EscapeOutput
	}
}

/** The page shell config passed by the page template (see templates/*.php → get_header( null, $args )). */
function resves_page_args() {
	return $GLOBALS['resves_page'] ?? array();
}

/** Static pieces of the page shell (sprite, svg defs, preloader, font faces). */
function resves_shell( $name ) {
	static $shell = null;
	if ( null === $shell ) {
		$shell = include get_template_directory() . '/inc/shells.php';
	}
	$html = $shell[ $name ] ?? '';
	// root paths of the static build → theme files.
	$html = preg_replace_callback( '#(src|href|data-src)="(/(?:img|fonts|assets)/[^"]+)"#', function ( $m ) {
		return $m[1] . '="' . esc_url( resves_asset( $m[2] ) ) . '"';
	}, $html );
	$html = preg_replace_callback( '#(data-srcset|srcset)="([^"]+)"#', function ( $m ) {
		return $m[1] . '="' . esc_attr( resves_srcset( $m[2] ) ) . '"';
	}, $html );
	return preg_replace_callback( '#url\((/(?:img|fonts)/[^)]+)\)#', function ( $m ) {
		return 'url(' . resves_asset( $m[1] ) . ')';
	}, $html );
}
