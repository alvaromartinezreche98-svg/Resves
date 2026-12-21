<?php
/**
 * ACF: Site settings (one page per language) and Local JSON in the theme (acf-json/).
 * Needs ACF Pro or Secure Custom Fields (options pages, repeaters).
 *
 * @package resves
 */

defined( 'ABSPATH' ) || exit;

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
				'redirect'   => true,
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

add_filter( 'acf/settings/save_json', fn() => get_template_directory() . '/acf-json' );
add_filter(
	'acf/settings/load_json',
	function ( $paths ) {
		$paths[] = get_template_directory() . '/acf-json';
		return array_unique( $paths );
	}
);

/* Without ACF the site cannot show its content: say so in the admin. */
add_action(
	'admin_notices',
	function () {
		if ( ! function_exists( 'get_field' ) ) {
			echo '<div class="notice notice-error"><p><strong>Resvés:</strong> install and activate ACF Pro (or Secure Custom Fields). The pages read all their content from it.</p></div>';
		}
	}
);
