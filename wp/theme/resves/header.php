<?php
/**
 * Page shell, top: <head>, the SVG sprite, the header. The page template passes its config as $args
 * (templates/*.php → get_header( null, $resves_page )).
 *
 * @package resves
 */

defined( 'ABSPATH' ) || exit;

$p = wp_parse_args(
	$args ?? array(),
	array(
		'page'       => resves_current_key(),
		'body'       => 'class="lp"',
		'html_class' => 'r',
		'preload'    => array(),
		'preloader'  => false,
		'parts'      => array( 'header', 'footer', 'dialog-quote' ),
		'head_js'    => array(),
		'tail_js'    => array(),
	)
);
$GLOBALS['resves_page'] = $p;

$body = (string) $p['body'];
if ( is_admin_bar_showing() ) {
	$body = preg_replace( '/class="([^"]*)"/', 'class="$1 admin-bar"', $body, 1 );
}
?><!doctype html>
<html lang="<?php echo 'en' === resves_lang() ? 'en' : 'pt-PT'; ?>" class="<?php echo esc_attr( $p['html_class'] ); ?>">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<link rel="preload" as="font" type="font/woff2" href="<?php echo esc_url( resves_asset( '/fonts/ptsans-400-latin.woff2' ) ); ?>" crossorigin>
<link rel="preload" as="font" type="font/woff2" href="<?php echo esc_url( resves_asset( '/fonts/ptsans-700-latin.woff2' ) ); ?>" crossorigin>
<style><?php echo resves_shell( 'fonts' ); // phpcs:ignore WordPress.Security.EscapeOutput -- theme file. ?></style>
<?php resves_preload_image( $p ); ?>
<?php wp_head(); ?>
</head>
<body <?php echo $body; // phpcs:ignore WordPress.Security.EscapeOutput -- from the page template. ?>>
<?php
wp_body_open();
echo resves_shell( 'sprite' ); // phpcs:ignore WordPress.Security.EscapeOutput -- theme file.
if ( $p['preloader'] ) {
	echo resves_shell( 'preloader' ); // phpcs:ignore WordPress.Security.EscapeOutput -- theme file.
}
echo resves_shell( 'defs' ); // phpcs:ignore WordPress.Security.EscapeOutput -- theme file.
foreach ( array( 'skip-link', 'header' ) as $resves_part ) {
	if ( in_array( $resves_part, (array) $p['parts'], true ) ) {
		get_template_part( 'template-parts/chrome/' . $resves_part, null, $p );
	}
}
