<?php
/**
 * Theme supports, image sizes, a lean <head>.
 *
 * @package resves
 */

defined( 'ABSPATH' ) || exit;

add_action(
	'after_setup_theme',
	function () {
		add_theme_support( 'post-thumbnails' );
		add_theme_support( 'html5', array( 'search-form', 'gallery', 'caption', 'style', 'script' ) );
		add_theme_support( 'title-tag' ); // the title comes from the SEO tab (inc/seo.php) or the SEO plugin.
		load_theme_textdomain( 'resves', get_template_directory() . '/languages' );
	}
);

/* The design's photos are 800 / 1600 / 2400 px wide; WordPress makes the in-between sizes. */
add_filter( 'big_image_size_threshold', fn() => 2560 );

/* A lean head: the site has its own styles and no block content. */
add_action(
	'init',
	function () {
		remove_action( 'wp_head', 'print_emoji_detection_script', 7 );
		remove_action( 'wp_print_styles', 'print_emoji_styles' );
		remove_action( 'wp_head', 'wp_generator' );
		remove_action( 'wp_head', 'wlwmanifest_link' );
		remove_action( 'wp_head', 'rsd_link' );
		remove_action( 'wp_head', 'wp_shortlink_wp_head' );
		remove_action( 'wp_head', 'rest_output_link_wp_head' );
		remove_action( 'wp_head', 'wp_oembed_add_discovery_links' );
		remove_action( 'wp_head', 'rel_canonical' ); // inc/seo.php prints it.
		remove_action( 'wp_head', 'wp_robots', 1 );  // inc/seo.php prints it.
	}
);
add_action(
	'wp_enqueue_scripts',
	function () {
		if ( is_admin() ) {
			return;
		}
		wp_dequeue_style( 'wp-block-library' );
		wp_dequeue_style( 'wp-block-library-theme' );
		wp_dequeue_style( 'global-styles' );
		wp_dequeue_style( 'classic-theme-styles' );
	},
	100
);

/* The pages are built from fields: no block editor on them (it would only show an empty canvas). */
add_filter(
	'use_block_editor_for_post',
	function ( $use, $post ) {
		return 'page' === $post->post_type ? false : $use;
	},
	10,
	2
);
