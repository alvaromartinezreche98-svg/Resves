<?php
/**
 * Template Name: Redirect to the home page
 *
 * For parent pages that only hold an address (thank-you/ → its children). 301 to the home page of the language.
 *
 * @package resves
 */

defined( 'ABSPATH' ) || exit;

wp_safe_redirect( resves_url( 'home' ), 301 );
exit;
