<?php
/**
 * Resvés — ACF registration (generated alongside tools/make_acf.py; see docs/ACF_FIELDS.md).
 * Copy into the theme as inc/resves-acf.php and add `require get_template_directory() . '/inc/resves-acf.php';` to functions.php.
 * Needs ACF Pro (options pages, repeaters, gallery). Polylang is optional: without it everything reads the English settings.
 */

defined( 'ABSPATH' ) || exit;

/** Languages that get their own copy of Site settings: code => label. */
function resves_langs() {
	return array(
		'en' => 'English',
		'pt' => 'Português',
	);
}

/** Current language code (Polylang), 'en' when Polylang is not active or the language is unknown. */
function resves_lang() {
	$lang = function_exists( 'pll_current_language' ) ? pll_current_language( 'slug' ) : '';
	return array_key_exists( (string) $lang, resves_langs() ) ? $lang : 'en';
}

/**
 * A Site settings value in the current language, falling back to English when the PT copy is empty.
 * Usage: echo esc_html( resves_opt( 'phone' ) );  foreach ( (array) resves_opt( 'plans' ) as $plan ) { … }
 */
function resves_opt( $name, $lang = null ) {
	if ( ! function_exists( 'get_field' ) ) {
		return null;
	}
	$lang  = $lang ? $lang : resves_lang();
	$value = get_field( $name, 'resves_' . $lang );
	if ( ( null === $value || '' === $value || array() === $value || false === $value ) && 'en' !== $lang ) {
		$value = get_field( $name, 'resves_en' );
	}
	return $value;
}

add_action(
	'acf/init',
	function () {
		if ( ! function_exists( 'acf_add_options_page' ) ) {
			return;
		}
		acf_add_options_page(
			array(
				'page_title' => __( 'Site settings', 'resves' ),
				'menu_title' => __( 'Site settings', 'resves' ),
				'menu_slug'  => 'resves-site',
				'capability' => 'edit_pages',
				'icon_url'   => 'dashicons-admin-site',
				'position'   => 59,
				'redirect'   => true, // opens the first language.
			)
		);
		foreach ( resves_langs() as $code => $label ) {
			acf_add_options_sub_page(
				array(
					/* translators: %s: language name */
					'page_title'  => sprintf( __( 'Site settings · %s', 'resves' ), $label ),
					'menu_title'  => $label,
					'menu_slug'   => 'resves-site-' . $code,
					'parent_slug' => 'resves-site',
					'capability'  => 'edit_pages',
					'post_id'     => 'resves_' . $code,
				)
			);
		}
	}
);

/* ACF Local JSON lives in the theme: acf-json/ (copied from wp/acf-json/). */
add_filter(
	'acf/settings/save_json',
	function () {
		return get_stylesheet_directory() . '/acf-json';
	}
);
add_filter(
	'acf/settings/load_json',
	function ( $paths ) {
		$paths[] = get_stylesheet_directory() . '/acf-json';
		return array_unique( $paths );
	}
);

add_action(
	'after_setup_theme',
	function () {
		register_nav_menus(
			array(
				'primary' => __( 'Header menu', 'resves' ),
				'footer'  => __( 'Footer · Explore', 'resves' ),
			)
		);
	}
);

/* Field labels, “(optional)” and form errors are translatable strings (Languages → Translations). */
add_action(
	'init',
	function () {
		if ( ! function_exists( 'pll_register_string' ) ) {
			return;
		}
		$strings = array(
			'Name', 'Email', 'Work email', 'Company name', '(optional)', 'When would you like to move in?',
			'How many people are on your team?', 'Tell us more about what you\'re looking for', 'What are you looking for?',
			'How many people?', 'Preferred day', 'Preferred time', 'Anything we should know?', 'Choose', 'Cancel',
			'Please add your name.', 'Please add an email we can reply to.', 'Please pick a date.', 'Please add your team size.',
			'Please choose one.', 'Please pick a day.', 'Please choose morning or afternoon.', 'Please accept to send.',
		);
		foreach ( $strings as $s ) {
			pll_register_string( $s, $s, 'Resvés forms' );
		}
	}
);
