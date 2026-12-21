<?php
/**
 * Page shell, bottom: footer, quote bar, WhatsApp button, the form pop-ups, scripts.
 *
 * @package resves
 */

defined( 'ABSPATH' ) || exit;

$p = resves_page_args();
foreach ( array( 'footer', 'quote-bar', 'whatsapp', 'dialog-quote', 'dialog-quote-offices', 'dialog-visit', 'dialog-visit-offices' ) as $resves_part ) {
	if ( in_array( $resves_part, (array) ( $p['parts'] ?? array( 'footer', 'dialog-quote' ) ), true ) ) {
		get_template_part( 'template-parts/chrome/' . $resves_part, null, $p );
	}
}
wp_footer();
?>
</body>
</html>
